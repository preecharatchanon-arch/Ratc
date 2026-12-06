"""Verify exact traced contrast, aperture coverage and a narrow mounting envelope."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from dataclasses import replace
import csv

import numpy as np

from optimize import ROOT, POWER, APERTURE, DEV, HELD, reference, candidate, adjusted, exact, evaluate, write
from prototype import device, WL, EVALUATION, vertex_power
from collections import defaultdict

OLD=tuple((d,g,0.,p) for label,d,g,p in EVALUATION)
STRESS=(HELD[1],HELD[2],HELD[8],HELD[10],HELD[11])
CORNER_LEVELS=(.05,.005,.20,.125)
LABELS=("carrier_radius_mm","exit_power_d","a4_um","placement_mm")


def read_local(name):
    with (ROOT/name).open() as handle:
        return list(csv.DictReader(handle))


def frozen(row):
    part,_=candidate(float(row["radius_mm"]))
    return adjusted(part,[float(row[k]) for k in ("da4_um","da6_um","da8_um")])


def score_job(task):
    tag,stacks,n,subset,view_list=task
    results=[]
    for i,(condition,row) in enumerate(zip(view_list,exact(stacks,view_list,n),strict=True)):
        d,g,a,p=condition
        results.append(dict(design=tag,grid=n,subset=subset,view=i,distance_mm=d,
                            gaze_deg=g,azimuth_deg=a,pupil_mm=p,**row))
    return results


def mounted(stacks,radius,delta):
    dr,dp,da,dz=delta
    output=[]
    for wl, (front,rear,contact,exit) in zip(WL,stacks,strict=True):
        changed=device(POWER,"silicone",radius+dr).front(wl)[:2]
        front,rear_new=[replace(s,z=p.z) for s,p in zip(changed,(front,rear),strict=True)]
        radial=np.column_stack((np.linspace(0,APERTURE/2,121),np.zeros(121)))
        min_gap=np.min(contact.geometry(radial)[0]-rear_new.geometry(radial)[0])
        lift=max(0.,.020-min_gap)
        curvature=dp/(1000*(exit.n1-exit.n0))
        base=replace(exit.surface,z=exit.z+lift,cx=exit.cx+curvature,cy=exit.cy+curvature,
                     a4=exit.a4+da/1000)
        surfaces=[front,rear_new,replace(contact,z=contact.z+lift),replace(exit,surface=base)]
        moved=[]
        for surface in surfaces:
            if hasattr(surface,"surface"):
                moved.append(replace(surface,surface=replace(surface.surface,z=surface.z+dz)))
            else:
                moved.append(replace(surface,z=surface.z+dz))
        assert np.isfinite([s.geometry(radial)[0] for s in moved]).all()
        assert np.diff([s.geometry(radial)[0] for s in moved],axis=0).min()>.01
        output.append(moved)
    return output


def stress_job(task):
    design,label,radius,settings=task
    stacks=mounted(design,radius,settings)
    return [dict(corner=label,view=i,**dict(zip(LABELS,settings)),
                 **evaluate(stacks,(POWER,POWER),condition,97,diameter=APERTURE))
            for i,condition in enumerate(STRESS)]


def aggregate(all_rows):
    groups=defaultdict(dict)
    for row in all_rows:
        tag=(row["design"],row["grid"],row["subset"])
        assert row["view"] not in groups[tag]
        groups[tag][row["view"]]=row
    output=[]
    for (key,n,subset),rows in groups.items():
        ref=groups[("reference",n,subset)]
        base=groups[("blueprint",n,subset)]
        assert rows.keys()==ref.keys()==base.keys()
        paired=[(rows[i]["fixed"],ref[i]["fixed"],base[i]["fixed"],i)
                for i in rows if rows[i]["status"]==ref[i]["status"]==base[i]["status"]=="ok"]
        greatest=min(paired,key=lambda x:x[0]-x[1])
        output.append(dict(design=key,grid=n,subset=subset,compared=len(paired),total=len(rows),
                           median=np.median([a for a,b,c,i in paired]),
                           reference_median=np.median([b for a,b,c,i in paired]),
                           worst_gap_vs_reference=greatest[0]-greatest[1],worst_view=greatest[3],
                           worst_change_vs_blueprint=min(a-c for a,b,c,i in paired),
                           largest_gain_vs_blueprint=max(a-c for a,b,c,i in paired),
                           passes=(len(paired)==len(rows) and greatest[0]-greatest[1]>=-.030)))
    return output


def main():
    selected=read_local("selected.csv")[0]
    control=read_local("refined-reference.csv")[0]
    sharper_ref=adjusted(reference(float(control["radius_mm"])),
                         [float(control[k]) for k in ("da4_um","da6_um","da8_um")])
    designs=[("blueprint",candidate(80.)[0]),("reference",reference()),
             ("selected",frozen(selected)),("reoptimized_reference",sharper_ref)]
    work=[(tag,stacks,n,subset,v) for (tag,stacks),n,(subset,v) in
          product(designs,(97,129),(("fresh",HELD),("original",OLD)))]
    stress=[(designs[2][1],"nominal",float(selected["radius_mm"]),(0.,)*4)]
    stress.extend((designs[2][1],"/".join(str(i) for i in signs),float(selected["radius_mm"]),
                   tuple(s*x for s,x in zip(signs,CORNER_LEVELS,strict=True)))
                  for signs in product((-1,1),repeat=4))
    with ProcessPoolExecutor(max_workers=6) as pool:
        all_rows=[x for rows in pool.map(score_job,work) for x in rows]
        stress_rows=[x for rows in pool.map(stress_job,stress) for x in rows]
    first={(r["design"],r["subset"],r["view"]):r for r in all_rows if r["grid"]==97}
    deltas=[]
    for r in all_rows:
        if r["grid"]==129:
            base=first[r["design"],r["subset"],r["view"]]
            assert r["status"]==base["status"]
            if r["status"]=="ok":
                deltas.append(abs(r["fixed"]-base["fixed"]))
    assert len(deltas)>80 and max(deltas)<.005
    write("grid-check.csv",[dict(paired=len(deltas),max_score_difference=max(deltas))])
    write("evaluation.csv",all_rows)
    write("comparison.csv",aggregate(all_rows))
    stronger=[]
    for n,subset in product((97,129),("fresh","original")):
        rows={tag:{r["view"]:r for r in all_rows if (r["design"],r["grid"],r["subset"])==(tag,n,subset)}
              for tag in ("selected","reoptimized_reference")}
        assert rows["selected"].keys()==rows["reoptimized_reference"].keys()
        pairs=[(r["fixed"],rows["reoptimized_reference"][v]["fixed"],v)
               for v,r in rows["selected"].items()
               if r["status"]==rows["reoptimized_reference"][v]["status"]=="ok"]
        worst=min(pairs,key=lambda p:p[0]-p[1])
        stronger.append(dict(grid=n,subset=subset,compared=len(pairs),total=len(rows["selected"]),
                             selected_median=np.median([a for a,b,v in pairs]),
                             reference_median=np.median([b for a,b,v in pairs]),
                             worst_gap=worst[0]-worst[1],worst_view=worst[2],
                             passes=len(pairs)==len(rows["selected"]) and worst[0]-worst[1]>=-.030))
    write("refined-comparison.csv",stronger)
    write("corner_evaluation.csv",stress_rows)
    base={r["view"]:r["fixed"] for r in stress_rows if r["corner"]=="nominal"}
    held_scores={r["view"]:r["fixed"] for r in all_rows
                 if r["grid"]==97 and r["design"]=="selected" and r["subset"]=="fresh"}
    assert max(abs(base[i]-held_scores[HELD.index(v)]) for i,v in enumerate(STRESS)) < 1e-11
    corner=defaultdict(list)
    for row in stress_rows:
        if row["corner"]!="nominal":
            corner[row["corner"]].append(base[row["view"]]-row["fixed"] if row["status"]=="ok" else 1.)
    write("corner_summary.csv",[dict(corner=key,worst_loss=max(losses),passes=max(losses)<=.030)
                                for key,losses in corner.items()])


if __name__=="__main__":
    main()
