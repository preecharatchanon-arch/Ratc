"""Refit the shifted design on development views with paired contrast floors."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from scipy.optimize import lsq_linear

from recovery import VIEWS, WL, write
from report import load
from vertex_trial import placed, FRESH, STRESS_VIEWS
from screen import grid, at_case, aimed_paths, PUPIL_Z, REAR_Z, PIVOT_Z, evaluate, vertex_power
from freeform_trial import DEVELOPMENT

LIMITS = np.array([12., 5., 5., 5.])/1000
DEVELOP = DEVELOPMENT + ((290,0,0,5),(700,0,0,6),(525,32,15,5),(460,28,80,6),
                         (np.inf,18,50,5),(np.inf,29,50,6),(np.inf,33,80,5))
CHALLENGE = {**VIEWS,"near_known":FRESH[4],"far_wide":FRESH[3],
             "distance_wide_check":STRESS_VIEWS[3]}


def add(form, delta):
    last = form[-1]
    base = replace(last.base,a4=last.base.a4+delta[0],a6=last.base.a6+delta[1])
    return [*form[:-1],replace(last,base=base,free=tuple(np.asarray(last.free)+delta[2:]))]


def hessian(form, targets):
    rows=[]
    for view in DEVELOP:
        case=at_case(view,WL[1])
        points,*_=grid(33,case.pupil,WL[1])
        path, _,_=aimed_paths(form,case,points,True)
        source=0. if np.isinf(view[0]) else 1000/(view[0]-PIVOT_Z+REAR_Z)
        q=source-np.asarray(targets)
        curv=q/(1+(PUPIL_Z-REAR_Z)*q/1000)
        x,y=points.T
        inputs=np.column_stack((np.ones(len(x)),x,y,x*x/2000,y*y/2000,x*y/1000))
        coef=np.linalg.lstsq(inputs,path-(points**2 @ curv)/2000,rcond=None)[0]
        rows.extend((coef[3],coef[4],np.sqrt(2)*coef[5]))
    return np.asarray(rows)


def run(item):
    sphere,arch,shift=item
    spec, base,_=placed(sphere,arch,0.)
    _,shifted,_=placed(sphere,arch,shift)
    origin = hessian(shifted[1],spec.targets)
    pert=np.eye(4)*LIMITS*.02
    derivative=np.column_stack([(hessian(add(shifted[1],p),spec.targets)
                                -hessian(add(shifted[1],-p),spec.targets))/.04 for p in pert])
    fit=lsq_linear(np.vstack((derivative,np.eye(4)*.12)),np.r_[-origin,np.zeros(4)],bounds=(-1,1))
    assert fit.success
    initial=np.asarray([evaluate(base,spec.targets,v,49).get("fixed",np.nan) for v in DEVELOP])
    candidates=[]
    for fraction in (0,.25,.5,.75,1):
        delta=fraction*fit.x*LIMITS
        tested=[add(form,delta) for form in shifted]
        scores=np.asarray([evaluate(tested,spec.targets,v,49).get("fixed",np.nan) for v in DEVELOP])
        power=lambda forms: [vertex_power([*forms[1][:-1],forms[1][-1].base],i) for i in (0,1)]
        assert np.allclose(power(tested),power(shifted),rtol=0,atol=1e-12)
        paired=scores-initial
        available=np.isfinite(scores).all() and np.isfinite(initial).all()
        loss=float(min(paired)) if available else -np.inf
        gain=float(np.median(paired)) if available else -np.inf
        merit=float(np.median(scores)) if available else -np.inf
        # Prioritize the paired floor, then median absolute performance.
        candidates.append((loss,gain,merit,fraction,delta,tested))
    selected=max(candidates,key=lambda p:(p[0]>=-.020, p[2] if p[0]>=-.020 else p[0]))
    loss,gain,_,fraction,delta,form=selected
    eval_data=[]
    for n, (label,view) in product((97,129),CHALLENGE.items()):
        a=evaluate(base,spec.targets,view,n)
        b=evaluate(form,spec.targets,view,n)
        eval_data.append(dict(sphere=sphere,architecture=arch,grid=n,view=label,
                              base_status=a["status"],trial_status=b["status"],
                              base_score=a.get("fixed"),trial_score=b.get("fixed"),
                              delta=b["fixed"]-a["fixed"] if a["status"]==b["status"]=="ok" else None))
    profile=dict(sphere=sphere,architecture=arch,shift_mm=shift,fraction=fraction,
                 worst_development_delta=loss,median_development_delta=gain,
                 **dict(zip(("a4_change_um","a6_change_um","aniso_change_um","cross_change_um"),delta*1000)))
    return profile,eval_data


def main():
    assert set(CHALLENGE.values()).isdisjoint(DEVELOP)
    jobs=[(int(r["sphere"]),int(r["architecture"]),float(r["selected_mm"]))
          for r in load("vertex_selection.csv")]
    with ProcessPoolExecutor(max_workers=4) as pool:
        studies=list(pool.map(run,jobs))
    write("refit_selection.csv",[p for p,_ in studies])
    write("refit_evaluation.csv",[r for _,rows in studies for r in rows])


if __name__=="__main__":
    main()
