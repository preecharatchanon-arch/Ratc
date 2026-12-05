"""Refocus diagnosis and a signed multi-factor screen."""
import csv


import numpy as np
from scipy.linalg import hadamard
from sensitivity import ROOT, LEVELS, CASES, vary, run_tasks, compare, save
from redesign import (WL, WEIGHTS, NEUTRAL, FREQUENCIES, DIRECTIONS, at_case,
                      grid, wave, spectral)

FOCUS=np.round(np.arange(-.16,.161,.01),2)
NEW=[(360,0,115,5),(460,28,95,5),(700,30,30,5),(np.inf,30,150,6),(310,25,115,4)]
CAPS={"radius":2,"common_power":.02,"opposed_power":.02,"freeform":.25,
      "decenter":.2,"axis":.5,"wedge":6}


def mtf_refocus(spec, cond, mount):
    n=97
    lines,tilts=[],[]
    for wl in WL:
        case=at_case(cond,wl)
        xy,metric,shifts,aff,inv=grid(n,case.pupil,wl)
        w,coverage=wave(spec,case,xy,mount)
        if coverage<1:
            return None
        affine=inv@w
        tilts.append(affine[1:])
        focus=FOCUS[:,None]*np.sum(xy**2,axis=1)/2000
        e=np.exp(1j*metric.phase*((w-aff@affine)+focus))
        o=[]
        for x,y in shifts:
            dx,dy=int(np.floor(x)),int(np.floor(y))
            u,v=x-dx,y-dy
            result=np.zeros(len(FOCUS),complex)
            for i,j,f in ((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)):
                if f:
                    a,b=metric.pairs(dx+i,dy+j)
                    result+=f*np.sum(e[:,a].conj()*e[:,b],axis=1)/len(xy)
            o.append(result)
        lines.append(np.transpose(o))
    tilts=np.asarray(tilts)
    angles=(FREQUENCIES[:,None,None]*DIRECTIONS[None]).reshape(8,2)*180/np.pi
    phase=np.exp(2j*np.pi*(tilts-tilts[1])@angles.T)
    summed=np.sum(WEIGHTS[:,None,None]*np.array(lines)*phase[:,None,:],axis=0)
    score=abs(summed).reshape(-1,2,4).min(axis=2).mean(axis=1)
    fixed=spectral(spec,cond,n,mount)["broadband"]
    assert abs(score[len(FOCUS)//2]-fixed)<1e-9
    peak=np.argmax(score)
    return dict(fixed=fixed,peak_score=score[peak],focus_d=FOCUS[peak],
                boundary=peak in (0,len(FOCUS)-1))


def cell(r):
    for condition in CASES:
        if tuple(map(float,condition[:3]))==tuple(float(r[x]) for x in
                                                ("worst_distance_mm","worst_gaze_deg","worst_azimuth_deg")):
            return condition
    raise ValueError(r)


def first_failures(records,mode):
    failures=[]
    for sign in (-1,1):
        fail=[r for r in records if r["mode"]==mode and float(r["level"])*sign>0
              and r["pass_screen"]=="False"]
        if fail:
            failures.append(min(fail,key=lambda r:abs(float(r["level"]))))
    return failures


def diagnose(records):
    defined=["radius","common_power","opposed_power"]
    candidates=[r for m in LEVELS if m not in defined for r in first_failures(records,m)]
    focus=[]
    for mode in defined:
        eligible=first_failures(records,mode)
        if eligible:
            focus.append(max(eligible,key=lambda r:float(r["max_loss"])))
    if candidates:
        focus.append(max(candidates,key=lambda r:float(r["max_loss"])))
    rows=[]
    for r in focus:
        c=cell(r)
        mode=r["mode"]
        level=float(r["level"])
        settings=[("nominal",{}),("affected",{mode:level})]
        if mode=="radius":
            settings.append(("recalibrated",{"radius_cal":level}))
        for label,change in settings:
            spec,m=vary(**change)
            result=mtf_refocus(spec,c,m) if float(r["gap_min_mm"])>0 else None
            rows.append(dict(mode=mode,level=level,state=label,distance_mm=c[0],gaze_deg=c[1],
                             azimuth_deg=c[2],pupil_mm=c[3],**(result or {})))
    save("refocus.csv",rows)
    return rows


def budget(records):
    output={}
    for mode,cap in CAPS.items():
        sizes=LEVELS[mode]
        passed=[]
        for size in sizes:
            at_or_below=[r for r in records if r["mode"]==mode and abs(float(r["level"]))<=size]
            if max(float(r["max_loss"]) for r in at_or_below)<=.01:
                passed.append(size)
        output[mode]=min(max(passed,default=sizes[0]/2),cap)
    save("joint_budget.csv",[dict(parameter=k,level=v) for k,v in output.items()])
    return output


def combined(records):
    budget_values=budget(records)
    signs=hadamard(8)[:,1:]
    signs=np.vstack((signs,-signs))
    scenarios=[(f"{scale:g}_{i+1}",{k:scale*v*sgn for (k,v),sgn in zip(budget_values.items(),sign)})
               for scale in (1.,.5) for i,sign in enumerate(signs)]
    base65,base97=run_tasks([("nominal",{},n,NEW) for n in (65,97)])
    tasks=[(label,settings,65,NEW) for label,settings in scenarios]
    first=[compare(r,base65) for r in run_tasks(tasks)]
    def loss(group):
        return max(r["loss"] if r["loss"] is not None else 1. for r in group)
    peaks=[max(range(i,i+16),key=lambda j:loss(first[j])) for i in (0,16)]
    repeat=[compare(rows,base97) for rows in run_tasks(
        [(scenarios[i][0],scenarios[i][1],97,NEW) for i in peaks])]
    save("joint.csv",[row for group in [*first,*repeat] for row in group])
    save("joint_settings.csv",[dict(case=label,**settings) for label,settings in scenarios])
    for i,r in zip(peaks,repeat):
        scale=scenarios[i][0].split("_")[0]
        blocks=first[:16] if scale=="1" else first[16:]
        print("joint",scale,"worst in grid65",loss(first[i]),"grid97",loss(r),
              "nominal gate passes",sum(loss(x)<=.02 for x in blocks),"of",len(blocks),flush=True)


if __name__=="__main__":
    with (ROOT/"single_factor_summary.csv").open() as f:
        records=list(csv.DictReader(f))
    print("Refocus rows",diagnose(records),flush=True)
    combined(records)
