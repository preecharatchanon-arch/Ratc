"""Fit small surface changes and test them with exact broadband ray tracing."""
from dataclasses import dataclass, replace
import csv
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import lsq_linear

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"model"))
from receiver import (BUILD, CASE, TARGET, Mount, PupilMTF, DIRECTIONS, FREQUENCIES,
                      pupil_grid, target_curvature, remove_tilt_and_measure,
                      stack, calibrate, opd, vertex_power)

ORIGINAL=BUILD
LOW_DISPERSION=replace(BUILD,name="lower dispersion",carrier_nd=1.53,carrier_abbe=44.)
WL=(486.13,587.56,656.27)
WEIGHTS=np.array([.25,.5,.25])
NEUTRAL=Mount()
STRESS=Mount(dx=.10,dy=-.10,axis=.25)
SCALES=np.array([7,3,6,6])/1000

FIT=[(400,0,115,5),(np.inf,0,115,5),(400,17,115,5),(400,30,115,5),
     (250,24,70,5),(600,24,160,5),(np.inf,24,25,5),(400,24,70,5)]
HOLD=[(300,0,115,5),(500,0,115,5),(350,12,45,5),(600,20,135,5),
      (300,26,140,5),(450,28,70,5),(np.inf,29,90,5),(600,30,20,5),
      (350,27,45,3),(600,26,145,6),(np.inf,30,145,6),(500,26,52,5)]

@dataclass(frozen=True)
class Design:
    name: str
    build: object
    curvatures: tuple
    coeff: np.ndarray


def shape(p,case=CASE,mount=NEUTRAL):
    return stack(p.curvatures,p.coeff,case,mount,build=p.build)


def constraints(p,mount=NEUTRAL):
    s=shape(p,mount=mount)
    theta=np.linspace(0,2*np.pi,144,endpoint=False)
    radius=np.linspace(0,19,65)
    xy=(radius[:,None,None]*np.column_stack((np.cos(theta),np.sin(theta)))[None]).reshape(-1,2)
    placed=s[-1]
    a=placed.surface.base
    nominal=[*s[:-1],a]
    rx=np.array([vertex_power(nominal,i) for i in (0,1)])
    if mount==NEUTRAL:
        assert np.max(abs(rx-TARGET))<1e-6
    gap=(s[2].geometry(xy)[0]-s[1].geometry(xy)[0]).min()
    thick=(s[3].geometry(xy)[0]-s[2].geometry(xy)[0]).min()
    return float(gap),float(thick)


@lru_cache(maxsize=None)
def grid(n,diameter,wl):
    xy,mask=pupil_grid(n,diameter)
    metric=PupilMTF(xy,mask,wl)
    cutoff=diameter/(wl*1e-6)*np.pi/180
    shifts=((n-1)*(FREQUENCIES/cutoff)[:,None,None]*DIRECTIONS[None]).reshape(-1,2)
    affine=np.column_stack((np.ones(len(xy)),xy))
    return xy,metric,shifts,affine,np.linalg.pinv(affine)


def at_case(condition,wavelength):
    d,g,a,p=condition
    return replace(CASE,distance=d,field=g,azimuth=a,pupil=p,wavelength=wavelength)


def wave(p,case,xy,mount):
    path,footprint=opd(shape(p,case,mount),case,xy)
    clear=np.linalg.norm(footprint-[mount.dx,mount.dy],axis=1)<=p.build.diameter/2
    return path-np.sum(xy**2*target_curvature(case.distance),axis=1)/2000,float(clear.mean())


def spectral(p,condition,n,mount,wave_model=wave):
    lines,tilts,coverage,hstats=[],[],[],()
    for wl in WL:
        case=at_case(condition,wl)
        xy,metric,shifts,aff,aff_inv=grid(n,case.pupil,wl)
        w,cover=wave_model(p,case,xy,mount)
        coverage.append(cover)
        if cover<1:
            continue
        coeff=aff_inv@w
        field=np.exp(1j*metric.phase*(w-aff@coeff))
        samples=[]
        for x,y in shifts:
            dx,dy=int(np.floor(x)),int(np.floor(y))
            u,v=x-dx,y-dy
            otf=0j
            for i,j,f in ((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)):
                if f>0:
                    a,b=metric.pairs(dx+i,dy+j)
                    otf+=f*np.vdot(field[a],field[b])/len(field)
            samples.append(otf)
        lines.append(np.asarray(samples))
        tilts.append(coeff[1:])
        if wl==WL[1]:
            _,h,_=remove_tilt_and_measure(xy,w)
            hstats=(np.trace(h)/2,np.ptp(np.linalg.eigvalsh(h)))
    result=dict(coverage=min(coverage))
    if min(coverage)<1:
        return result
    center=np.array(lines)
    tilts=np.array(tilts)
    angular_f=(FREQUENCIES[:,None,None]*DIRECTIONS[None]).reshape(8,2)*180/np.pi
    broad=WEIGHTS@(center*np.exp(2j*np.pi*((tilts-tilts[1])@angular_f.T)))
    values=abs(broad).reshape(2,4).min(axis=1)
    mono=abs(center[1]).reshape(2,4).min(axis=1).mean()
    return dict(result,broadband=values.mean(),broadband_20=values[0],broadband_45=values[1],
                monochromatic=mono,blue_red_arcmin=np.linalg.norm(tilts[0]-tilts[2])*180/np.pi*60,
                green_x_mrad=tilts[1,0]*1000,green_y_mrad=tilts[1,1]*1000,
                mean_d=hstats[0],meridional_gap_d=hstats[1])


def low_order(p):
    r=[]
    for cond in FIT:
        case=at_case(cond,WL[1])
        xy,*_=grid(37,case.pupil,case.wavelength)
        w,_=wave(p,case,xy,NEUTRAL)
        _,h,_=remove_tilt_and_measure(xy,w)
        r.extend((h[0,0],h[1,1],np.sqrt(2)*h[0,1]))
    return np.array(r)/np.sqrt(len(FIT))


def fit_delta(p):
    step=np.eye(4)*.0005
    jacobian=np.column_stack([(low_order(replace(p,coeff=p.coeff+e))-
                              low_order(replace(p,coeff=p.coeff-e)))/.001 for e in step])
    jacobian=jacobian*SCALES
    base=low_order(p)
    ls=lsq_linear(np.vstack((jacobian,np.eye(4)*.01)),np.r_[-base,np.zeros(4)],
                  bounds=(-1,1))
    assert ls.success
    return ls.x*SCALES


def evaluate(p,conditions,n,label,mount):
    return [dict(candidate=p.name,subset=label,n=n,distance_mm=c[0],gaze_deg=c[1],
                 azimuth_deg=c[2],pupil_mm=c[3],**spectral(p,c,n,mount)) for c in conditions]


def save(name,rows):
    with (ROOT/name).open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader()
        out.writerows(rows)


def main():
    with (ROOT/"model/legacy/mounting_surface_coefficients.csv").open() as f:
        r=next(x for x in csv.DictReader(f) if x["rx"]=="minus2_cyl_minus1" and x["profile"]=="V4 freeform")
    coeff=np.array([float(r[k])/1000 for k in ("a4_um","a6_um","xy4_aniso_um","xy4_cross_um")])
    specs,training,qualified=[],[],{}
    for label,build in (("original",ORIGINAL),("low_dispersion",LOW_DISPERSION)):
        calib=calibrate(build,TARGET)
        base=Design(f"{label}_0",build,calib,coeff)
        delta=fit_delta(base)
        print(label,"fitted step (um)",delta*1000,flush=True)
        for fraction in (0,.25,.5,.75,1.):
            p=replace(base,name=f"{label}_{fraction:g}",coeff=coeff+fraction*delta)
            gap,thick=constraints(p)
            spec=dict(candidate=p.name,carrier_nd=build.carrier_nd,carrier_abbe=build.carrier_abbe,
                      fraction=fraction,min_gap_mm=gap,min_film_mm=thick,
                      extra_x_mm_inverse=calib[0],extra_y_mm_inverse=calib[1],
                      **dict(zip(("a4_um","a6_um","aniso_um","cross_um"),1000*p.coeff)))
            if gap<=0 or thick<.18:
                specs.append(dict(spec,eligible=False))
                continue
            results=evaluate(p,FIT,49,"training",NEUTRAL)
            training.extend(results)
            values=np.array([r.get("broadband",np.nan) for r in results])
            if fraction==0:
                baseline=values[:2]
            eligible=np.all(np.isfinite(values)) and np.min(values[:2]-baseline)>=-.02
            score=.5*np.median(values)+.5*min(values)
            specs.append(dict(spec,eligible=eligible,selection_score=score))
            if eligible:
                qualified[p.name]=(p,score)
            print(p.name,"score",round(score,5),"min film mm",round(thick,5),"eligible",eligible,flush=True)
    save("candidates.csv",specs)
    save("training.csv",training)
    selected=max(qualified.values(),key=lambda entry:round(entry[1],8))[0]
    original_shape=max((v for k,v in qualified.items() if k.startswith("original_")),
                       key=lambda entry:round(entry[1],8))[0]
    print("SELECTED",selected.name,"SHAPE-ONLY",original_shape.name,flush=True)
    pilots={"baseline":qualified["original_0"][0],"shape_only":original_shape,
            "carrier_only":qualified["low_dispersion_0"][0],"selected":selected}
    held=[]
    for name,p in pilots.items():
        held.extend(evaluate(replace(p,name=name),HOLD,97,"held",NEUTRAL))
    for name in ("baseline","selected"):
        p=replace(pilots[name],name=name)
        held.extend(evaluate(p,HOLD,97,"held_misalignment",STRESS))
        grid_controls=[FIT[2],HOLD[5]]
        low=evaluate(p,grid_controls,97,"grid_control",NEUTRAL)
        high=evaluate(p,grid_controls,129,"grid_control",NEUTRAL)
        err=max(abs(a["broadband"]-b["broadband"]) for a,b in zip(low,high))
        assert err<.005,err
        held.extend(low+high)
        assert min(constraints(p,STRESS))>0
        print(name,"max grid convergence error",err,flush=True)
    save("held.csv",held)
    for subset in ("held","held_misalignment"):
        base=[r for r in held if r["subset"]==subset and r["candidate"]=="baseline"]
        for name in dict.fromkeys(r["candidate"] for r in held if r["subset"]==subset):
            group=[r for r in held if r["subset"]==subset and r["candidate"]==name]
            common=[(a["broadband"],b["broadband"]) for a,b in zip(base,group)
                    if "broadband" in a and "broadband" in b]
            old,new=np.transpose(common)
            print(subset,name,len(common),"min",new.min(),"median",np.median(new),
                  "worst paired delta",min(new-old),flush=True)


if __name__=="__main__":
    main()
