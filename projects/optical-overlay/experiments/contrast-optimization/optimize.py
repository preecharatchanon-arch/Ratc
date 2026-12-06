"""Optimize nominal broadband contrast on the actual −2 D bench."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"moderate-power-prototype"))
from spacing import placed, select
from prototype import device, form, from_record, read, WL, PIVOT_Z, REAR_Z, PUPIL_Z, grid, at_case, aimed_paths
from screen import PICTURE, WEIGHTS, evaluate, vertex_power

POWER = -2
APERTURE = 38
# Predeclare cases without using the preceding study's nominal evaluation tuples.
DEV = ((np.inf,0,0,4),(np.inf,0,0,5.5),(315,0,0,5),(430,0,0,4),
       (380,15,0,5),(np.inf,19,0,5),(380,23,0,5),(np.inf,24,0,5),
       (395,27,0,5.5),(360,29,0,6))
HELD = ((np.inf,0,0,3.5),(np.inf,0,0,6),(305,0,0,5),(350,0,0,6),
        (470,0,0,3),(385,16,0,5),(np.inf,18,0,4),(410,21,0,5),
        (np.inf,22,0,5.5),(380,25,0,5),(np.inf,26,0,5),(365,29,0,5.5))
BOUNDS = np.array([7., 3., 1.2])  # um, normalized at 12 mm
RADII = (65.,80.,100.,130.)
FREQUENCIES = (20,45)


@dataclass(frozen=True)
class Asphere:
    surface: object
    a8: float

    def __getattr__(self, key):
        return getattr(object.__getattribute__(self,"surface"),key)

    def geometry(self, points):
        sag, slope = self.surface.geometry(points)
        r2 = np.sum((points-np.array([self.dx,self.dy]))**2,axis=1)/144
        return sag + self.a8*r2**4, slope + (8*self.a8/144*r2**3)[:,None]*(points-[self.dx,self.dy])


def adjusted(stacks, delta):
    da,db,dc = np.asarray(delta)*.001
    return [[*s[:-1],Asphere(replace(s[-1],a4=s[-1].a4+da,a6=s[-1].a6+db),dc)] for s in stacks]


def write(name, rows):
    with (ROOT/name).open("w",newline="") as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def reference(radius=None):
    active=next(r for r in read("frozen.csv") if r["sphere_d"]=="-2" and r["design"]=="reference")
    p,k,r,c=from_record(active)
    return form(device(p,k,r if radius is None else radius),c if radius is None or radius == r else (0.,0.))


def candidate(radius):
    record=next(r for r in read("frozen.csv") if r["sphere_d"]=="-2" and r["design"]=="silicone")
    p,k,_,c=from_record(record)
    raw=form(device(p,k,radius),c)
    shift=select(p,k,raw,reference())["shift_mm"]
    return placed(raw,p,shift),shift


def wave(stack, condition, wavelength, n):
    d,g,a,p = condition
    xy,metric,shifts,affine,inverse=grid(n,p,wavelength)
    path,inside,_=aimed_paths(stack,at_case(condition,wavelength),xy,True,APERTURE)
    assert inside.all(), condition
    source=0 if np.isinf(d) else 1000/(d-PIVOT_Z+REAR_Z)
    behind=source-POWER
    curvature=behind/(1+(PUPIL_Z-REAR_Z)*behind/1000)
    residual=path - np.sum(xy**2,axis=1)*curvature/2000
    fit=inverse @ residual
    return residual-affine @ fit,fit[1:],metric,shifts


def stencil(metric, shift):
    x,y=shift
    dx,dy=int(np.floor(x)),int(np.floor(y))
    u,v=x-dx,y-dy
    parts=[]
    for i,j,w in ((0,0,(1-u)*(1-v)),(0,1,(1-u)*v),(1,0,u*(1-v)),(1,1,u*v)):
        if w:
            a,b=metric.pairs(dx+i,dy+j)
            parts.append((a,b,np.full(len(a),w/metric.count)))
    return tuple(np.concatenate(k) for k in zip(*parts,strict=True))


def build(stacks, variant, n=33):
    epsilon=.10
    plus=[adjusted(stacks,x*epsilon) for x in np.eye(3)[:variant]]
    minus=[adjusted(stacks,-x*epsilon) for x in np.eye(3)[:variant]]
    scenarios=[]
    for condition in DEV:
        terms=[]
        waves=[wave(s,condition,w,n) for s,w in zip(stacks,WL,strict=True)]
        base_tilt=waves[1][1]
        shifts_modes=[]
        for k,(raw,tilt,metric,shifts) in enumerate(waves):
            perturbations = [(wave(a[k],condition,WL[k],n),wave(b[k],condition,WL[k],n))
                             for a,b in zip(plus,minus,strict=True)]
            phase_slope=metric.phase*np.column_stack([(hi[0]-lo[0])/(2*epsilon) for hi,lo in perturbations])
            tilt_slope=np.column_stack([(hi[1]-lo[1])/(2*epsilon) for hi,lo in perturbations])
            shifts_modes.append((raw,tilt,metric,shifts,phase_slope,tilt_slope))
        center_slopes=shifts_modes[1][-1]
        for k,(raw,tilt,metric,shifts,slope,tilt_slope) in enumerate(shifts_modes):
            baseline,gradient,weight,signal=[],[],[],[]
            for j,s in enumerate(shifts):
                left,right,mass=stencil(metric,s)
                baseline.append(metric.phase*(raw[right]-raw[left])+2*np.pi*((tilt-base_tilt)@PICTURE[j]))
                direction=slope[right]-slope[left]+2*np.pi*(PICTURE[j]@(tilt_slope-center_slopes))
                padded=np.zeros((len(left),3))
                padded[:,:variant]=direction
                gradient.append(padded)
                weight.append(mass*WEIGHTS[k])
                signal.append(np.full(len(left),j))
            terms.append((np.concatenate(baseline),np.vstack(gradient),np.concatenate(weight),np.concatenate(signal)))
        scenarios.append(tuple(np.concatenate(w,axis=0) for w in zip(*terms,strict=True)))
    return scenarios


def surrogate(scenarios, params):
    value,jac=[],[]
    for phase,grad,w,channel in scenarios:
        theta=phase+grad@params
        illumination=w*np.exp(1j*theta)
        complex_sum=lambda v: np.bincount(channel,weights=v.real,minlength=8)+1j*np.bincount(channel,weights=v.imag,minlength=8)
        otf=complex_sum(illumination)
        derivative=np.array([complex_sum(1j*illumination*grad[:,i]) for i in range(3)]).T
        mtf=np.abs(otf)
        indices=np.argmin(mtf.reshape(2,4),axis=1)+[0,4]
        value.append(mtf[indices].mean())
        jac.append((np.real(np.conj(otf)[:,None]*derivative)/np.maximum(mtf[:,None],1e-12))[indices].mean(axis=0))
    return np.array(value),np.array(jac)


def exact(stacks, views, n):
    return [evaluate(stacks,(POWER,POWER),condition,n,diameter=APERTURE) for condition in views]


def geometrically_valid(stacks):
    r=np.linspace(0,19,512)
    coords=np.column_stack((r,np.zeros_like(r)))
    z=np.stack([s.geometry(coords)[0] for s in stacks[1]])
    return np.isfinite(z).all() and np.diff(z,axis=0).min()>.01 and (z[-1]-z[-2]).min()>=1.00


def trial(task):
    radius,order,is_reference=task
    stacks,shift=(reference(radius),0.) if is_reference else candidate(radius)
    target=np.array([r["fixed"] for r in exact(reference(),DEV,65)])
    objective_reference=np.zeros_like(target) if is_reference else target
    models=build(stacks,order)
    test_point=np.array([.14,-.21,.05 if order==3 else 0.])
    _,grad=surrogate(models,test_point)
    finite=np.column_stack([(surrogate(models,test_point+e)[0]-surrogate(models,test_point-e)[0])/2e-5
                            for e in np.eye(3)*1e-5])
    assert np.max(abs(finite-grad))<1e-6
    options=[]
    def loss(x):
        p=np.pad(x,(0,3-order))
        score,jac=surrogate(models,p)
        gap=(objective_reference-score)/.022
        weights=np.exp(gap-logsumexp(gap))
        error=.022*logsumexp(gap)+.15*np.mean(objective_reference-score)+.00012*np.sum(x*x)
        gradient=-(weights+.15/len(weights)) @ jac[:,:order]+.00024*x
        return error,gradient
    starts=(np.zeros(order),np.array([1.,-1.,.3])[:order],np.array([-1.,1.,-.3])[:order])
    for p in starts:
        fit=minimize(loss,p,jac=True,method="L-BFGS-B",bounds=[(-x,x) for x in BOUNDS[:order]],
                     options={"maxiter":65,"ftol":2e-8})
        options.append(np.pad(fit.x,(0,3-order)))
    design_rows=[]
    for p in [np.zeros(3), options[np.argmin([loss(p[:order])[0] for p in options])]]:
        for fraction in ((0.,) if not np.any(p) else (.50,.75,1.)):
            values=p*fraction
            modified=adjusted(stacks,values)
            assert np.allclose([vertex_power(modified[1],i) for i in (0,1)],
                               [vertex_power(stacks[1],i) for i in (0,1)],rtol=0,atol=1e-10)
            if not geometrically_valid(modified):
                continue
            data=exact(modified,DEV,65)
            if not all(r["status"]=="ok" for r in data):
                continue
            diffraction=np.array([r["fixed"] for r in data])
            ref_gap=diffraction-target
            design_rows.append(dict(radius_mm=radius,order=2*order+2,shift_mm=shift,fraction=fraction,
                                    design="single_element" if is_reference else "overlay",
                                    da4_um=values[0],da6_um=values[1],da8_um=values[2],
                                    dev_worst=min(ref_gap),dev_median=np.median(ref_gap),
                                    dev_minimum_score=min(diffraction),dev_median_score=np.median(diffraction),
                                    surrogate_max_error=np.max(abs(surrogate(models,values)[0]-diffraction))))
    print("finished",radius,order,flush=True)
    return design_rows


def main():
    assert set(DEV).isdisjoint(HELD)
    with ProcessPoolExecutor(max_workers=5) as pool:
        work=list(product(RADII,(2,3),(False,)))
        refs=pool.map(trial,product((85.,120.,170.),(2,3),(True,)))
        overlays=pool.map(trial,work)
        fit=[r for rows in overlays for r in rows]
        controls=[r for rows in refs for r in rows]
    write("development.csv",fit+controls)
    winner=max(fit,key=lambda r:(r["dev_worst"],r["dev_median"]))
    write("selected.csv",[winner])
    write("refined-reference.csv",[max(controls,key=lambda r:(r["dev_minimum_score"],r["dev_median_score"]))])


if __name__=="__main__":
    main()
