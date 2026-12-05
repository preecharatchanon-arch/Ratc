"""Test central-power correction of a rigid patch on a known mismatched carrier."""
from dataclasses import replace
from functools import lru_cache,partial
from concurrent.futures import ProcessPoolExecutor
import os
import numpy as np
from scipy.optimize import brentq
from sensitivity import CASES, V10, vary, save
from interface import stack_with_gap
from contact_geometry import matrix_power
from redesign import CASE, NEUTRAL, TARGET, spectral, opd, target_curvature

CELLS=[CASES[i] for i in (0,2,3,4,6)]


def modify(s,delta):
    rotated=s[-1]
    free=rotated.surface
    base=free.base
    changed=replace(base,cx=base.cx+delta[0],cy=base.cy+delta[1])
    return [*s[:-1],replace(rotated,surface=replace(free,base=changed))]


def power(s,i):
    return matrix_power([*s[:-1],s[-1].surface.base],i)


@lru_cache(maxsize=None)
def tune(radius):
    p,_=vary(radius=radius)
    s,_=stack_with_gap(p,CASE,"filled")
    adjustment=tuple(brentq(lambda d:power(modify(s,(d,d)),i)-target,-.003,.003)
                     for i,target in enumerate(TARGET))
    assert max(abs(power(modify(s,adjustment),i)-target)
               for i,target in enumerate(TARGET))<1e-8
    return adjustment


def traced(p,case,xy,mount,radius,adjusted):
    s,_=stack_with_gap(p,case,"filled")
    if adjusted:
        s=modify(s,tune(radius))
    path,foot=opd(s,case,xy)
    target=np.sum(xy**2*target_curvature(case.distance),axis=1)/2000
    return path-target,float(np.mean(np.linalg.norm(foot,axis=1)<=19))


def inspect(config):
    radius,adjusted,grid=config
    p,_=vary(radius=radius)
    s,_=stack_with_gap(p,CASE,"filled")
    if adjusted:
        s=modify(s,tune(radius))
    a=np.linspace(0,2*np.pi,144,endpoint=False)
    r=np.linspace(0,19,65)
    q=(r[:,None,None]*np.column_stack((np.cos(a),np.sin(a)))[None]).reshape(-1,2)
    assert np.min(s[3].geometry(q)[0]-s[2].geometry(q)[0]) >= .18
    result=[]
    for cond in CELLS:
        optics=spectral(p,cond,grid,NEUTRAL,
                        wave_model=partial(traced,radius=radius,adjusted=adjusted))
        result.append(dict(radius_delta_mm=radius,adjusted=adjusted,n=grid,distance_mm=cond[0],
                           gaze_deg=cond[1],azimuth_deg=cond[2],pupil_mm=cond[3],**optics))
    return result


def main():
    nominal,_=stack_with_gap(V10,CASE,"filled")
    r0=1/nominal[1].cx
    fill=nominal[2].n0
    analytics=[]
    for r in sorted([0,*np.array([.1,.2,.5,1,2,5]),*-np.array([.1,.2,.5,1,2,5])]):
        p,_=vary(radius=r)
        s,_=stack_with_gap(p,CASE,"filled")
        approx=1000*(fill-1)*(s[1].cx-1/r0)
        exact=power(s,0)-power(nominal,0)
        analytics.append(dict(radius_delta_mm=r,approx_delta_d=approx,exact_delta_d=exact,
                              residual_d=exact-approx,
                              cx_correction_mm_inv=tune(r)[0]))
    save("gap_power_analytic.csv",analytics)
    configs=[(r,f,65) for r in (-5,-2,0,2,5) for f in (False,True)]
    repeats=[(-5,f,97) for f in (False,True)]+[(0,False,97),(5,False,97),(5,True,97)]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("OPTICS_WORKERS","4"))) as pool:
        raw=list(pool.map(inspect,configs+repeats))
    expected={key:rows for key,rows in zip(configs,raw)}
    for (r,f,n),rows in zip(repeats,raw[len(configs):]):
        diff=max(abs(a["broadband"]-b["broadband"])
                 for a,b in zip(rows,expected[r,f,65]))
        assert diff<.005,diff
    save("carrier_specific_compensation.csv",[r for group in raw for r in group])
    for conf,rows in zip(configs,raw):
        print(conf,"min",min(r["broadband"] for r in rows),"axial",rows[0]["broadband"],flush=True)


if __name__=="__main__":
    main()
