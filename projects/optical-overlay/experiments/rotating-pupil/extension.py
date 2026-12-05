"""Aperture extension of the winning rear-contact design, with a fresh profile fit."""
from dataclasses import replace
from pathlib import Path
import csv
import numpy as np
from design import Build,CASES,calibrate,tune,overlay,reference,score,min_thickness,aim
from relative_wavefront import analyse

ROOT=Path(__file__).resolve().parent

def run():
    builds=[Build(f'{d} mm rear conformal',d,t,.02,1.46,True)
            for d,t in [(38,1.05),(40,1.15),(42,1.25)]]
    cases=[CASES[5],CASES[6],CASES[7],replace(CASES[7],name='35 deg wide diagonal shifted',azimuth=45,pupil_shift=.5)]
    rows=[]
    for label,target in [('plus2',(2.,2.)),('minus2_cyl_minus1',(-2.,-3.))]:
        for b in builds:
            extra=calibrate(b,target)
            a=tune(b,extra,target)
            for c in cases:
                st=overlay(b,extra,a,c)
                row=dict(build=b.name,rx=label,case=c.name,centre_mm=b.thickness,
                         min_thickness_mm=min_thickness(st,b.diameter,2,c.decenter))
                try:
                    base=reference(target,c.wavelength)
                    p,rms,ray,coverage=score(st,c,b.diameter,6,2)
                    bp,_,br,_=score(base,c)
                    row.update(coverage=coverage,worst_meridian_error_D=np.linalg.norm(p-bp,ord=2),
                               chief_ray_delta_prism_D=100*np.linalg.norm(ray-br),relative_mtf_fixed=None)
                    if coverage==1.:
                        g=np.linspace(-c.pupil/2,c.pupil/2,65);x,y=np.meshgrid(g,g)
                        mask=x*x+y*y<=(c.pupil/2)**2+1e-10
                        xy=np.c_[x[mask],y[mask]]
                        op,xy_front=aim(st,c,coordinates=xy,path=True,aperture_surface=2)
                        if np.max(np.linalg.norm(xy_front-[c.decenter,0.],axis=1))<=b.diameter/2:
                            bp,_=aim(base,c,coordinates=xy,path=True)
                            row['relative_mtf_fixed']=analyse(op-bp,xy,mask,c.wavelength,g[1]-g[0])[2]
                    row['status']='ok' if row['relative_mtf_fixed'] is not None else 'no phase score when clipped'
                except ValueError as exc:
                    row.update(coverage='',worst_meridian_error_D='',chief_ray_delta_prism_D='',
                               relative_mtf_fixed='',status=str(exc))
                rows.append(row)
    with (ROOT/'rear_aperture_extension.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

if __name__=='__main__':run()
