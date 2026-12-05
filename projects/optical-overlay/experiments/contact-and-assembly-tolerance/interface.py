"""Trace two interface limits for a nominal rigid patch on a different base."""
from dataclasses import replace
from itertools import product
from functools import partial
from concurrent.futures import ProcessPoolExecutor
import os
import numpy as np
from sensitivity import CASES, V10, vary, shape, save
from redesign import CASE, NEUTRAL, opd, target_curvature, spectral
from contact_geometry import sag, matrix_power


def stack_with_gap(p,case,kind):
    conformal=shape(p,case)
    if kind=="conformal":
        return conformal,0.
    nominal=shape(V10,case)
    r0=1/nominal[1].cx
    rr=1/conformal[1].cx
    lift=max(0.,float(sag(19,rr)-sag(19,r0)))
    filler=1. if kind=="air" else conformal[2].n0
    front_of_film=replace(nominal[2],z=nominal[2].z+lift,n0=filler)
    wrapped=nominal[3]
    free=wrapped.surface
    back_of_film=replace(wrapped,surface=replace(free,base=replace(free.base,z=free.base.z+lift)))
    rear_carrier=replace(conformal[1],n1=filler)
    return [conformal[0],rear_carrier,front_of_film,back_of_film],lift


def test_wave(p,case,xy,mount,kind):
    s,_=stack_with_gap(p,case,kind)
    op,foot=opd(s,case,xy)
    coverage=np.mean(np.linalg.norm(foot,axis=1)<=p.build.diameter/2)
    return op-np.sum(xy**2*target_curvature(case.distance),axis=1)/2000,float(coverage)


def task(config):
    dr,kind=config
    p,_=vary(radius=dr)
    s,lift=stack_with_gap(p,CASE,kind)
    raw=s[:3]+[s[-1].surface.base]
    x,y=(matrix_power(raw,i) for i in (0,1))
    values=[]
    for cond in (CASES[0],CASES[2],CASES[3],CASES[4],CASES[6]):
        r=spectral(p,cond,65,NEUTRAL,wave_model=partial(test_wave,kind=kind))
        values.append(dict(delta_radius_mm=dr,interface=kind,lift_um=1000*lift,rx_x_d=x,rx_y_d=y,
                           distance_mm=cond[0],gaze_deg=cond[1],azimuth_deg=cond[2],pupil_mm=cond[3],**r))
    return values


if __name__=="__main__":
    configs=list(product((-5,-2,0,2,5),("conformal","filled","air")))
    with ProcessPoolExecutor(max_workers=int(os.environ.get("OPTICS_WORKERS","4"))) as pool:
        cases=list(pool.map(task,configs))
    save("interface.csv",[r for group in cases for r in group])
    label0,label1=cases[6:8]
    assert max(abs(a["broadband"]-b["broadband"]) for a,b in zip(label0,label1))<1e-10
    for group in cases:
        print(group[0]["delta_radius_mm"],group[0]["interface"],
              "Rx",group[0]["rx_x_d"],group[0]["rx_y_d"],
              "Min/axial score",min(row.get("broadband",0) for row in group),
              group[0].get("broadband"),flush=True)
