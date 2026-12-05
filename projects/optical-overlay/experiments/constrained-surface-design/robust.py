"""Optimize over multiple gaze directions and verify on locked exact ray traces."""
import csv
from dataclasses import replace
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from redesign import (FIT, Design, ORIGINAL, NEUTRAL, STRESS, WL, WEIGHTS,
                      DIRECTIONS, FREQUENCIES, constraints, evaluate, grid,
                      at_case, wave, save)

ROOT=Path(__file__).resolve().parent
EXTRA=[(600,30,20,5),(500,30,0,5),(650,29,45,5),(375,27,90,5),
       (np.inf,30,115,5),(480,29,145,5),(275,23,35,5),(550,21,100,5)]
DEV=FIT+EXTRA
HELD=[(325,0,115,5),(575,0,115,5),(425,15,58,5),(275,22,102,5),
      (525,24,15,5),(375,28,33,5),(675,30,12,5),(625,30,28,5),
      (np.inf,28,48,5),(425,29,84,5),(525,31,108,5),(325,27,128,5),
      (775,29,162,5),(475,32,150,6),(550,30,17,6),(350,25,64,3)]
SCALES=np.array([3.,2.,2.,2.])/1000
TOL=np.where(np.array([c[1] for c in DEV])==0,.004,.013)


def read_designs():
    with (ROOT/"initial_design_candidates.csv").open() as f:
        specs={r["candidate"]:r for r in csv.DictReader(f)}
    def load(key,name):
        row=specs[key]
        coeff=np.array([float(row[k])/1000 for k in ("a4_um","a6_um","aniso_um","cross_um")])
        cx,cy=(float(row[k]) for k in ("extra_x_mm_inverse","extra_y_mm_inverse"))
        return Design(name,ORIGINAL,(cx,cy),coeff)
    return load("original_0","V5"),load("original_1","V9")


def make_plan(base,n):
    plans=[]
    for condition in DEV:
        material=[]
        for wl in WL:
            case=at_case(condition,wl)
            xy,m,shifts,aff,inv=grid(n,case.pupil,wl)
            center,cov=wave(base,case,xy,NEUTRAL)
            assert cov==1
            slopes=[]
            for v in np.eye(4)*SCALES*.1:
                pos,_=wave(replace(base,coeff=base.coeff+v),case,xy,NEUTRAL)
                neg,_=wave(replace(base,coeff=base.coeff-v),case,xy,NEUTRAL)
                slopes.append((pos-neg)/.2)
            linear=np.column_stack((center,*slopes))
            affine=inv@linear
            phase=m.phase*(linear-aff@affine)
            pairs=[]
            for index,(x,y) in enumerate(shifts):
                dx,dy=int(np.floor(x)),int(np.floor(y))
                u,v=x-dx,y-dy
                weight=((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v))
                for a,b,f in weight:
                    if f==0:
                        continue
                    j,k=m.pairs(dx+a,dy+b)
                    pairs.append((index,f,phase[k]-phase[j]))
            material.append((affine[1:],pairs))
        # Fold cross-color chief shift into the phase, removing one common tilt.
        angular=(FREQUENCIES[:,None,None]*DIRECTIONS[None]).reshape(8,2)*180/np.pi
        data,indices,weights=[],[],[]
        for i,(tilt,pairs) in enumerate(material):
            shift=2*np.pi*angular@(tilt-material[1][0])
            for index,f,row in pairs:
                data.append(row+shift[index])
                indices.extend([index]*len(row))
                weights.extend([f*WEIGHTS[i]/len(xy)]*len(row))
        plans.append((np.vstack(data),np.array(indices),np.array(weights)))
    return plans


def predict(plans,x):
    basis=np.r_[1.,x]
    values=[]
    for phases,bin_ids,w in plans:
        p=phases@basis
        real=np.bincount(bin_ids,weights=w*np.cos(p),minlength=8)
        imag=np.bincount(bin_ids,weights=w*np.sin(p),minlength=8)
        values.append(np.hypot(real,imag).reshape(2,4).min(axis=1).mean())
    return np.array(values)


def objective(scores,x):
    return .55*min(scores)+.45*scores.mean()-.002*(x@x)


def run_search(base,prior):
    plans=make_plan(base,33)
    anchor=predict(plans,np.zeros(4))
    floors=anchor-TOL
    exact_base=evaluate(base,DEV,49,"development",NEUTRAL)
    exact_anchor=np.array([r["broadband"] for r in exact_base])
    tries=[np.zeros(4)]
    prior_delta=(prior.coeff-base.coeff)/SCALES
    for initial in (np.zeros(4),.5*prior_delta,prior_delta):
        def f(z):
            vals=predict(plans,z[:4])
            return -(.55*z[-1]+.45*vals.mean()-.002*(z[:4]@z[:4]))
        def feasible(z):
            return predict(plans,z[:4])-np.maximum(floors,z[-1])
        seed=np.r_[initial,min(predict(plans,initial))]
        sol=minimize(f,seed,method="SLSQP",bounds=[(-1,1)]*4+[(0,1)],
                     constraints=[{"type":"ineq","fun":feasible}],
                     options=dict(maxiter=45,ftol=1e-7,eps=1e-5))
        slack=min(feasible(sol.x))
        print("optimizer",sol.success,sol.nit,"minimum slack",slack,flush=True)
        if slack>=-1e-5:
            for t in (.75,1.):
                x=t*sol.x[:4]
                if all(np.max(abs(x-r))>.003 for r in tries):
                    tries.append(x)
    results=[]
    design_rows=[]
    for i,x in enumerate(tries):
        p=replace(base,name=f"candidate_{i}",coeff=base.coeff+SCALES*x)
        gap,thick=constraints(p)
        check=gap>0 and thick>=.18
        exact=evaluate(p,DEV,49,"development",NEUTRAL) if check else []
        values=np.array([r.get("broadband",np.nan) for r in exact])
        ok=check and np.all(np.isfinite(values)) and min(values-exact_anchor+TOL)>=-1e-10
        score=objective(values,x) if check and np.all(np.isfinite(values)) else float("-inf")
        predicted=predict(plans,x)
        for row,v in zip(exact,predicted):
            design_rows.append(dict(row,predicted_broadband=v))
        results.append((ok,score,i,p,x))
        print(p.name,"eligible",ok,"objective",score,"exact min",min(values) if len(values) else None,
              "paired min",min(values-exact_anchor) if len(values) else None,
              "max surrogate/grid error",max(abs(values-predicted)) if len(values) else None,
              "x",x,flush=True)
    eligible=[r for r in results if r[0]]
    _,_,i,design,_=max(eligible,key=lambda r:(r[1],-r[2]))
    selected=replace(design,name="V10")
    save("development.csv",design_rows)
    save("selected_surface.csv",[dict(candidate=selected.name,source=selected.name+"_"+str(i),
                               carrier_nd=ORIGINAL.carrier_nd,carrier_abbe=ORIGINAL.carrier_abbe,
                               min_gap_mm=constraints(selected)[0],min_film_mm=constraints(selected)[1],
                               extra_x_mm_inverse=selected.curvatures[0],extra_y_mm_inverse=selected.curvatures[1],
                               **dict(zip(("a4_um","a6_um","aniso_um","cross_um"),1000*selected.coeff)))])
    return selected,i


def comparison(old,new):
    lost=sum(a["coverage"]>b["coverage"] for a,b in zip(old,new))
    paired=np.array([(a["broadband"],b["broadband"]) for a,b in zip(old,new)
                     if "broadband" in a and "broadband" in b])
    a,b=paired.T
    return dict(shared=len(a),lost_coverage=lost,median_a=np.median(a),median_b=np.median(b),
                min_a=min(a),min_b=min(b),worst_paired=min(b-a),better=int(sum(b>a)))


def verify(base,prior,selected):
    rows=[]
    trace=[HELD[i] for i in (6,7,9,13)]
    negative=replace(STRESS,dx=-STRESS.dx,dy=-STRESS.dy,axis=-STRESS.axis)
    for p in (base,prior,selected):
        rows.extend(evaluate(p,HELD,97,"nominal",NEUTRAL))
        for m,label in ((STRESS,"pose_plus"),(negative,"pose_minus")):
            assert min(constraints(p,m))>0
            rows.extend(evaluate(p,trace,97,label,m))
        rows.extend(evaluate(p,[EXTRA[0]],97,"v9_known_failure",NEUTRAL))
    for p in (base,selected):
        subset=[HELD[i] for i in (6,9)]
        a=evaluate(p,subset,97,"grid",NEUTRAL)
        b=evaluate(p,subset,129,"grid",NEUTRAL)
        err=max(abs(x["broadband"]-y["broadband"]) for x,y in zip(a,b))
        assert err<.005
        print(p.name,"grid error max",err,flush=True)
        rows.extend(a+b)
    save("validation.csv",rows)
    summaries=[]
    for subset in ("nominal","pose_plus","pose_minus","v9_known_failure"):
        group={p.name:[r for r in rows if r["candidate"]==p.name and r["subset"]==subset]
               for p in (base,prior,selected)}
        for name in ("V9","V10"):
            d=comparison(group["V5"],group[name])
            passed=(subset=="nominal" and d["lost_coverage"]==0 and d["min_b"]-d["min_a"]>=.01
                    and d["median_b"]-d["median_a"]>=.02 and d["worst_paired"]>=-.02)
            summaries.append(dict(subset=subset,candidate=name,**d,
                                  nominal_gate=passed if subset=="nominal" else None))
            print(summaries[-1],flush=True)
    save("decision.csv",summaries)


if __name__=="__main__":
    a,b=read_designs()
    chosen,idx=run_search(a,b)
    print("LOCKED exact candidate",idx,flush=True)
    verify(a,b,chosen)
