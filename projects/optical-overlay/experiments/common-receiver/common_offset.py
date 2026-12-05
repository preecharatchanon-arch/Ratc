"""Check a single constant quadratic offset with fixed selection and validation cells."""
import csv
from dataclasses import replace
import numpy as np
from receiver import (ROOT, TARGET, CASE, BUILD, Mount, DESIGN_CASES, FOCUS,
                      DIRECTIONS, FREQUENCIES, PupilMTF, pupil_grid,
                      calibrate, stack, pupil_phase, remove_tilt_and_measure, write_csv)

def main():
    with (ROOT/"legacy"/"mounting_surface_coefficients.csv").open() as f:
        entry = next(r for r in csv.DictReader(f)
                     if r["rx"]=="minus2_cyl_minus1" and r["profile"]=="V4 freeform")
    coeff = np.array([float(entry[k])/1000 for k in
                      ("a4_um","a6_um","xy4_aniso_um","xy4_cross_um")])
    lens = stack(calibrate(BUILD,TARGET),coeff,CASE,Mount())
    grid = 129
    xy,mask = pupil_grid(grid,5.)
    metric = PupilMTF(xy,mask,CASE.wavelength)
    cutoff = 5./(CASE.wavelength*1e-6)*np.pi/180
    shifts = ((grid-1)*(FREQUENCIES/cutoff)[:,None,None]*DIRECTIONS[None,:,:]).reshape(-1,2)

    curves = []
    for name,distance,gaze,pupil in DESIGN_CASES[:7]:
        assert pupil==5
        case = replace(CASE,distance=distance,field=gaze,pupil=pupil)
        wave,coverage = pupil_phase(lens,case,xy,"overlay")
        assert coverage==1
        residual,_,_ = remove_tilt_and_measure(xy,wave)
        score = metric.samples(residual,shifts,FOCUS).reshape(-1,2,4).min(axis=2).mean(axis=1)
        curves.append(score)
    curves = np.array(curves)
    objective = curves[:4].min(axis=0)
    ties = np.flatnonzero(np.isclose(objective,max(objective),atol=1e-10,rtol=0))
    chosen = ties[np.argmin(abs(FOCUS[ties]))]
    zero = len(FOCUS)//2
    best = np.argmax(curves,axis=1)
    gap = curves[np.arange(len(best)),best,None]-curves
    feasible = FOCUS[np.max(gap,axis=0) <= .02]
    rows = []
    for i,(name,*_) in enumerate(DESIGN_CASES[:7]):
        allow = FOCUS[gap[i]<=.02]
        rows.append(dict(case=name,subset="fit" if i<4 else "validation",
                         fixed_mtf=curves[i,zero],shared_offset_d=FOCUS[chosen],
                         shared_mtf=curves[i,chosen],individual_offset_d=FOCUS[best[i]],
                         individual_mtf=curves[i,best[i]],within_margin_lo_d=min(allow),
                         within_margin_hi_d=max(allow)))
    write_csv("constant_offset.csv",rows)
    print(f"Common offset {FOCUS[chosen]:+.2f} D; offsets within .02 of individual optimum in all cells: {feasible}")
    for group in (curves[:4],curves[4:]):
        print(f"Worst case before/after constant correction: {group[:,zero].min():.5f}, {group[:,chosen].min():.5f}")

if __name__=="__main__":
    main()
