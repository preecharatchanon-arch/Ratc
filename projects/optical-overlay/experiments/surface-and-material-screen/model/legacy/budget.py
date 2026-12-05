"""V5: check signed, combined seating errors in several held viewing conditions."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import csv
import numpy as np
from design import Case, WAVELENGTHS, aim, reference, calibrate
from tolerance import BUILD, TARGETS, Mount, stack, shape_limits, sampling, compute, opd

ROOT = Path(__file__).resolve().parent
CASES = (
    Case('near_40cm',17,115,5,distance=400),
    Case('diag_24_left',24,45,5,pupil_shift=.5),
    Case('diag_24_right',24,135,5,pupil_shift=-.5),
    Case('diag_30_large',30,45,6),
    Case('diag_22_blue',22,37,5,wavelength=WAVELENGTHS[0]),
    Case('diag_22_red',22,37,5,wavelength=WAVELENGTHS[-1]),
)
# Signed corner screens, not statistical yields. Only X translation and X wedge are varied.
BUDGETS = {
    'loose': (.50,2.,.01,.010),
    'first_key': (.20,.75,.005,.006),
    'fine_key': (.10,.50,.003,.004),
    'tight_key': (.10,.25,.002,.003),
}
FLOOR = .90  # compare to the same viewing condition at nominal seating

def score(extra,coeff,case,mount,ref,pts,mask):
    surfaces=stack(extra,coeff,case,mount)
    gap,thick=shape_limits(surfaces)
    if min(gap,thick)<=0:
        raise ValueError('Nonpositive layer or optic thickness')
    op,footprint=opd(surfaces,case,pts)
    clear=np.linalg.norm(footprint-[mount.dx,mount.dy],axis=1)<=BUILD.diameter/2
    if not np.all(clear):
        return dict(status='clipped',coverage=float(np.mean(clear)))
    return dict(status='ok',coverage=1.,**compute(ref,op,pts,mask,case.wavelength,clear))

def main():
    prior=list(csv.DictReader((ROOT/'mounting_surface_coefficients.csv').open()))
    rows=[]
    for rx,target in TARGETS.items():
        extra=calibrate(BUILD,target)
        old=next(r for r in prior if r['rx']==rx and r['profile']=='V4 freeform')
        coeff=np.array([float(old[k])/1000 for k in ('a4_um','a6_um','xy4_aniso_um','xy4_cross_um')])
        for case in CASES:
            pts,mask=sampling(case.pupil)
            ref,_=aim(reference(target,case.wavelength),case,coordinates=pts,path=True)
            nominal=score(extra,coeff,case,Mount(),ref,pts,mask)
            assert nominal['status']=='ok'
            for key,(dx,axis,shape,wedge) in BUDGETS.items():
                for sx,sa,ss,sw in product((-1,1),repeat=4):
                    m=Mount(dx=sx*dx,axis=sa*axis,retention=1+ss*shape,wedge=sw*wedge)
                    result=score(extra,coeff,case,m,ref,pts,mask)
                    baseline=nominal['mtf_phase_fixed']
                    ratio=result['mtf_phase_fixed']/baseline if result['status']=='ok' else None
                    rows.append(dict(rx=rx,view=case.name,budget=key,dx_mm=m.dx,axis_deg=m.axis,
                                     curvature_multiplier=m.retention,wedge_edge_um=m.wedge*1000,
                                     nominal_mtf=baseline,mtf_retention=ratio,
                                     met_exploratory_target=ratio is not None and ratio>=FLOOR,
                                     **result))
    names=list(dict.fromkeys(k for r in rows for k in r))
    with (ROOT/'seating_budget.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=names);writer.writeheader();writer.writerows(rows)
    for rx in TARGETS:
        for budget in BUDGETS:
            selected=[r for r in rows if r['rx']==rx and r['budget']==budget]
            valid=[r for r in selected if r['mtf_retention'] is not None]
            worst=min(valid,key=lambda r:r['mtf_retention'])
            print(rx,budget,len(valid),len(selected),sum(r['met_exploratory_target'] for r in selected),
                  f"worst={worst['mtf_retention']:.4f}",worst['view'],flush=True)

if __name__=='__main__':
    main()
