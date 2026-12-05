"""Freeze the design and attribute modeled losses with pupil-phase controls."""
import csv
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT / "model"))
from receiver import (TARGET, CASE, BUILD, Mount, DESIGN_CASES, DIRECTIONS, FREQUENCIES,
                      PupilMTF, pupil_grid, calibrate, stack, opd, target_curvature,
                      remove_tilt_and_measure, aim)
from design import reference

def save(name, rows):
    with (ROOT/name).open("w",newline="") as f:
        writer=csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

def coefficients():
    with (ROOT/"model"/"legacy"/"mounting_surface_coefficients.csv").open() as f:
        r = next(r for r in csv.DictReader(f) if r["rx"]=="minus2_cyl_minus1" and r["profile"]=="V4 freeform")
    return np.array([float(r[k])/1000 for k in ("a4_um","a6_um","xy4_aniso_um","xy4_cross_um")])

def wave_at(case, xy, params):
    s = stack(*params,case,Mount())
    path,footprint = opd(s,case,xy)
    clear = np.linalg.norm(footprint,axis=1)<=BUILD.diameter/2
    w = path-np.sum(xy**2*target_curvature(case.distance),axis=1)/2000
    return w, clear.mean()

def shifts(case,n):
    cutoff=case.pupil/(case.wavelength*1e-6)*np.pi/180
    return ((n-1)*(FREQUENCIES/cutoff)[:,None,None]*DIRECTIONS[None,:,:]).reshape(-1,2)

def diagnose(case, n, params, group):
    xy,mask=pupil_grid(n,case.pupil)
    w,coverage=wave_at(case,xy,params)
    r=dict(group=group,case=case.name,distance_mm=case.distance,
           gaze_deg=case.field,azimuth_deg=case.azimuth,n=n,coverage=coverage)
    if coverage<1:
        return r
    residual,h,rms=remove_tilt_and_measure(xy,w)
    mean=np.trace(h)/2
    defocus=mean*np.sum(xy**2,axis=1)/2000
    cylinder=np.sum((xy@(h-mean*np.eye(2)))*xy,axis=1)/2000
    metric=PupilMTF(xy,mask,case.wavelength)
    offset=shifts(case,n)
    def measure(phase):
        return float(metric.samples(phase,offset).reshape(2,4).min(axis=1).mean())
    fixed, m, c, both, ideal = map(measure,(residual,residual-defocus,residual-cylinder,
                                            residual-defocus-cylinder,np.zeros_like(w)))
    return dict(r,mean_d=mean,meridians_gap_d=np.ptp(np.linalg.eigvalsh(h)),higher_rms_um=rms,
                fixed=fixed,remove_mean=m,remove_cylinder=c,remove_both=both,ideal=ideal,
                interaction=both-m-c+fixed,recovery_of_gap=(both-fixed)/(ideal-fixed)
                if ideal-fixed>1e-5 else np.nan)

def complex_otf(case, n, params, specimen="overlay"):
    xy,mask=pupil_grid(n,case.pupil)
    if specimen=="overlay":
        w,cov=wave_at(case,xy,params)
        assert cov==1
    else:
        lens=[replace(k,z=k.z+1.07) for k in reference(TARGET,case.wavelength)]
        path,footprint=aim(lens,case,coordinates=xy,path=True)
        assert np.max(np.linalg.norm(footprint,axis=1))<=19
        w=path-np.sum(xy**2*target_curvature(case.distance),axis=1)/2000
    metric=PupilMTF(xy,mask,case.wavelength)
    design=np.column_stack((np.ones(len(xy)),xy))
    affine=np.linalg.lstsq(design,w,rcond=None)[0]
    field=np.exp(1j*metric.phase*(w-design@affine))
    values=[]
    # Sub-pixel linear interpolation on the centered complex OTF. An analytic
    # phase factor restores the shift before summing the differently colored images.
    for x,y in np.vstack(([0.,0.],shifts(case,n))):
        dx,dy=int(np.floor(x)),int(np.floor(y))
        u,v=x-dx,y-dy
        overlap=0j
        for ox,oy,weight in ((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)):
            if weight:
                i,j=metric.pairs(dx+ox,dy+oy)
                overlap+=weight*np.vdot(field[i],field[j])/len(field)
        values.append(overlap)
    centered=np.array(values)
    phase_factor=np.exp(1j*metric.phase*case.pupil/(n-1) * (
        np.vstack(([0.,0.],shifts(case,n))) @ affine[1:]))
    return centered*phase_factor, centered, affine[1:]

def color(params, specimen="overlay"):
    weights=np.array([1.,2.,1.])/4
    rows=[]
    for dist,gaze in ((400,0),(400,17),(400,24),(400,30),(np.inf,30)):
        case=replace(CASE,distance=dist,field=gaze)
        line, centered, tilt=map(np.array,zip(*(complex_otf(replace(case,wavelength=wl),129,params,specimen)
                                                for wl in (486.13,587.56,656.27))))
        assert np.max(abs(line[:,0]-1))<1e-12
        def metric(z):
            return abs(z[1:]).reshape(2,4).min(axis=1)
        mono=metric(line[1])
        if specimen=="overlay":
            model=diagnose(case,129,params,"color")
            assert abs(mono.mean()-model["fixed"])<.002
        broad=metric(weights@line)
        aligned=metric(weights@centered)
        separation=np.linalg.norm(tilt[0]-tilt[-1])*180/np.pi*60
        rows.append(dict(distance_mm=dist,gaze_deg=gaze,azimuth_deg=case.azimuth,
                         mono_20=mono[0],mono_45=mono[1],three_line_20=broad[0],
                         three_line_45=broad[1],mono_avg=mono.mean(),three_line_avg=broad.mean(),
                         centered_three_line_avg=aligned.mean(),blue_red_tilt_separation_arcmin=separation))
    save("dispersion.csv" if specimen=="overlay" else "reference_dispersion.csv",rows)

def main():
    params=calibrate(BUILD,TARGET),coefficients()
    rows=[]
    for name,distance,gaze,pupil in DESIGN_CASES[:7]:
        case=replace(CASE,name=name,distance=distance,field=gaze,pupil=pupil)
        d=diagnose(case,129,params,"V7")
        if name in ("400mm_17deg","400mm_30deg"):
            lower=diagnose(case,97,params,"numerics")
            err=max(abs(d[k]-lower[k]) for k in ("fixed","remove_mean","remove_cylinder","remove_both"))
            assert err<.005
            print(name,"max grid difference",err)
        rows.append(d)
    for distance,gaze,az in product((250,400,600,np.inf),(17,24,30),(25,70,115,160)):
        case=replace(CASE,name=f"{distance}_{gaze}_{az}",distance=distance,field=gaze,azimuth=az)
        rows.append(diagnose(case,97,params,"stress"))
    save("ablation.csv",rows)
    color(params)
    color(params,"rear_aligned_reference")

if __name__=="__main__":
    main()
