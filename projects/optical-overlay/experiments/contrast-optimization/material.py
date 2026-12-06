"""Separate optical material drift from errors recoverable by tooling compensation."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np

from optimize import POWER, APERTURE, WL, evaluate, vertex_power, write
from validation import read_local, frozen, STRESS
from screen import index

INDICES=(1.411,1.414,1.417)
ABBES=(45.4,50.4,55.4)
PLACEMENTS=(-.75,0.,.75)


def configure(stacks, nd, vd, calibrate, placement):
    target=vertex_power(stacks[1],0)
    updated=[]
    for s,wl in zip(stacks,WL,strict=True):
        film=index(nd,vd,wl)
        updated.append([*s[:2],replace(s[2],n1=film),replace(s[3],surface=replace(s[3].surface,n0=film))])
    if calibrate:
        correction=(target-vertex_power(updated[1],0))/(1000*(1-nd))
        for s in updated:
            b=s[-1].surface
            s[-1]=replace(s[-1],surface=replace(b,cx=b.cx+correction,cy=b.cy+correction))
        assert abs(vertex_power(updated[1],0)-target)<1e-10
    for i,s in enumerate(updated):
        updated[i]=[*(replace(face,z=face.z+placement) for face in s[:3]),
                    replace(s[-1],surface=replace(s[-1].surface,z=s[-1].z+placement))]
    return updated,target


def trial(job):
    stacks,nd,vd,calibrate,placement=job
    adjusted,target=configure(stacks,nd,vd,calibrate,placement)
    error=vertex_power(adjusted[1],0)-target
    return [dict(nd=nd,abbe=vd,refit_vertex=calibrate,placement_mm=placement,
                 vertex_error_d=error,view=i,
                 **evaluate(adjusted,(POWER,POWER),v,97,diameter=APERTURE))
            for i,v in enumerate(STRESS)]


def main():
    stacks=frozen(read_local("selected.csv")[0])
    jobs=[(stacks,nd,vd,calibrate,0.) for nd,vd,calibrate in product(INDICES,ABBES,(False,True))]
    jobs.extend((stacks,1.414,50.4,False,placement) for placement in PLACEMENTS if placement)
    with ProcessPoolExecutor(max_workers=5) as pool:
        outcomes=list(pool.map(trial,jobs))
    base={r["view"]:r["fixed"] for group in outcomes for r in group
          if (r["nd"],r["abbe"],r["refit_vertex"],r["placement_mm"])==(1.414,50.4,False,0.)}
    summary=[]
    for group in outcomes:
        key={k:group[0][k] for k in ("nd","abbe","refit_vertex","placement_mm","vertex_error_d")}
        loss=[base[r["view"]]-r["fixed"] if r["status"]=="ok" else 1. for r in group]
        summary.append(dict(key,worst_loss=max(loss),passes=max(loss)<=.03))
    write("material_evaluation.csv",[r for group in outcomes for r in group])
    write("material_summary.csv",summary)


if __name__=="__main__":
    main()
