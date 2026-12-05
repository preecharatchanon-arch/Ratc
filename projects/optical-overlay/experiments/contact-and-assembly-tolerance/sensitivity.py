"""Frozen design error-budget tools for V10."""
from dataclasses import replace
from functools import lru_cache
import csv
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from robust import read_designs, HELD
from redesign import (CASE, ROOT, TARGET, NEUTRAL, constraints, evaluate, calibrate,
                      shape, vertex_power, save, spectral)

V5,_=read_designs()
with (ROOT/"selected_surface.csv").open() as f:
    s=next(csv.DictReader(f))
COEFF=np.array([float(s[k])/1000 for k in ("a4_um","a6_um","aniso_um","cross_um")])
V10=replace(V5,name="V10",coeff=COEFF)
DELTA=V10.coeff-V5.coeff
CASES=[HELD[i] for i in (0,1,2,6,9,10,13,14)]
LEVELS={
    "radius": (1,2,5,10), "radius_cal": (1,2,5,10),
    "common_power": (.01,.02,.05,.10), "opposed_power": (.01,.02,.05,.10),
    "freeform": (.1,.25,.5,1.), "decenter": (.1,.2,.5,1.),
    "axis": (.25,.5,1.,2.), "wedge": (3,6,10,15),
}


@lru_cache(maxsize=None)
def build_for(radius):
    return replace(V10.build,radius_mm=80+radius)


def vary(radius=0, radius_cal=0, common_power=0, opposed_power=0, freeform=0,
         decenter=0, axis=0, wedge=0):
    build=build_for(radius+radius_cal)
    extra=calibrate(build,TARGET) if radius_cal else V10.curvatures
    extra=tuple(np.asarray(extra)+(common_power+opposed_power*np.array([1,-1]))/490)
    coeff=COEFF+freeform*DELTA
    return replace(V10,build=build,curvatures=extra,coeff=coeff),replace(
        NEUTRAL,dx=decenter,dy=-decenter,axis=axis,wedge=wedge/1000)


def measures(p,mount):
    # Use geometric thickness sampling. Relaxed Rx assertion for deliberately
    # powered errors. Record actual powers in the aligned centered meridians.
    clear=shape(p,mount=mount)
    theta=np.linspace(0,2*np.pi,144,endpoint=False)
    rad=np.linspace(0,19,65)
    xy=(rad[:,None,None]*np.column_stack((np.cos(theta),np.sin(theta)))[None]).reshape(-1,2)
    h=[s.geometry(xy)[0] for s in clear]
    thickness=np.min(h[3]-h[2])
    gap=np.min(h[2]-h[1])
    nominal=shape(p)
    raw=[*nominal[:-1],nominal[-1].surface.base]
    rx=np.array([vertex_power(raw,i) for i in range(2)])
    return gap,thickness,*rx


def run(task):
    label,settings,n,cases=task
    p,mount=vary(**settings)
    gap,thick,x,y=measures(p,mount)
    meta=dict(mode=label,level=next(iter(settings.values()),0),gap_min_mm=gap,
              film_min_mm=thick,power_x_d=x,power_y_d=y,
              geometry_pass=gap>0 and thick>=.18)
    if not meta["geometry_pass"]:
        return [dict(meta,n=n,distance_mm=c[0],gaze_deg=c[1],azimuth_deg=c[2],pupil_mm=c[3]) for c in cases]
    return [dict(r,**meta) for r in evaluate(p,cases,n,"screen",mount)]


def run_tasks(tasks):
    with ProcessPoolExecutor(max_workers=int(os.environ.get("OPTICS_WORKERS", "4"))) as pool:
        return list(pool.map(run,tasks))


def compare(rows,baseline):
    values=[]
    for r,b in zip(rows,baseline):
        available="broadband" in r
        values.append(dict(r,loss=b["broadband"]-r["broadband"] if available else None,
                           new_clip=not available))
    return values


def check_reproduction(base):
    with (ROOT/"frozen_held_out_validation.csv").open() as f:
        old={(float(r["distance_mm"]),float(r["gaze_deg"]),float(r["azimuth_deg"]),
              float(r["pupil_mm"])):float(r["broadband"]) for r in csv.DictReader(f)
             if r["subset"]=="nominal" and r["candidate"]=="V10"}
    maximum=max(abs(r["broadband"]-old[c]) for r,c in zip(base,CASES))
    print("Frozen V10 max replay error",maximum,flush=True)
    assert maximum<1e-10


def main():
    base65,base97=run_tasks([("nominal",{},n,CASES) for n in (65,97)])
    check_reproduction(base97)
    err=max(abs(a["broadband"]-b["broadband"]) for a,b in zip(base65,base97))
    assert err<.003,err
    print("Nominal grid diff",err,flush=True)
    tasks=[(mode,{mode:sign*a},65,CASES) for mode,levels in LEVELS.items()
           for a in levels for sign in (-1,1)]
    raw=run_tasks(tasks)
    annotated=[compare(r,base65) for r in raw]
    def maximum(r):
        return max((i["loss"] if i["loss"] is not None else 1.) for i in r)
    verify_indices=set()
    for mode in LEVELS:
        cases=[(i,maximum(r)) for i,r in enumerate(annotated) if r[0]["mode"]==mode]
        verify_indices.add(max(cases,key=lambda t:t[1])[0])
        verify_indices.update(i for i,v in cases if min(abs(v-.02),abs(v-.01))<=.003)
    exact_tasks=[(tasks[i][0],tasks[i][1],97,CASES) for i in sorted(verify_indices)]
    exact=[compare(r,base97) for r in run_tasks(exact_tasks)]
    for k,v in zip(sorted(verify_indices),exact):
        print("recheck",v[0]["mode"],v[0]["level"],"65",maximum(annotated[k]),
              "97",maximum(v),flush=True)
    save("sweep.csv",[r for group in [*annotated,*exact] for r in group])
    save("baseline.csv",base65+base97)
    for k,v in zip(sorted(verify_indices),exact):
        annotated[k]=v
    result=[]
    for r in annotated:
        good=max((i for i in r if i["loss"] is not None),key=lambda a:a["loss"],default=r[0])
        result.append(dict(mode=r[0]["mode"],level=r[0]["level"],n=r[0]["n"],
                           max_loss=maximum(r),cases_with_coverage=sum(not i["new_clip"] for i in r),
                           worst_distance_mm=good["distance_mm"],worst_gaze_deg=good["gaze_deg"],
                           worst_azimuth_deg=good["azimuth_deg"],power_x_d=r[0]["power_x_d"],
                           power_y_d=r[0]["power_y_d"],film_min_mm=r[0]["film_min_mm"],
                           gap_min_mm=r[0]["gap_min_mm"],pass_screen=maximum(r)<=.02))
    save("single_factor_summary.csv",result)
    print("Finished single-factor table",len(result),flush=True)


if __name__=="__main__":
    main()
