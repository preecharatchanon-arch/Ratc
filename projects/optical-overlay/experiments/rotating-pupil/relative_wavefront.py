"""Relative wavefront and MTF screening in a phase-conjugate reference pupil."""
from pathlib import Path
import csv
import numpy as np
from design import BUILDS,CASES,overlay,reference,calibrate,aim

ROOT=Path(__file__).resolve().parent
TARGETS={'plus2':(2.,2.),'minus2_cyl_minus1':(-2.,-3.)}

def analyse(mismatch,xy,mask,wl,step):
    # Relative distortion after aligning chief rays via piston/tilt fitting.
    features=np.c_[np.ones(len(xy)),xy]
    fixed=mismatch-features@np.linalg.lstsq(features,mismatch,rcond=None)[0]
    defocus=np.sum(xy*xy,axis=1)
    design=np.c_[features,defocus]
    best=mismatch-design@np.linalg.lstsq(design,mismatch,rcond=None)[0]
    # "Refocused" means least-squares isotropic wavefront correction, not peak MTF.
    def mtf(wave):
        field=np.zeros(mask.shape,dtype=complex)
        field[mask]=np.exp(2j*np.pi*wave/(wl*1e-6))
        psf=np.abs(np.fft.fft2(field,s=(256,256)))**2
        otf=np.abs(np.fft.fft2(psf)); otf/=otf[0,0]
        q=.33*(max(xy[:,0])-min(xy[:,0]))/step
        a=np.arange(otf.shape[0])
        return min(np.interp(q,a,otf[0]),np.interp(q,a,otf[:,0]))
    return np.sqrt(np.mean(fixed**2))*1000,mtf(np.zeros(len(fixed))),mtf(fixed),mtf(best)

def run():
    out=[]
    data={(r['build'],r['prescription'],r['case']):r for r in csv.DictReader((ROOT/'rotating_pupil_results.csv').open())
          if r['profile']=='multi_gaze_profile'}
    for label,target in TARGETS.items():
        for build in BUILDS:
            if build.diameter<=24: continue
            extra=calibrate(build,target)
            for c in (CASES[i] for i in (0,1,2,3,5,6,11,13,14)):
                row=data[build.name,label,c.name]
                if row['status']!='full pupil': continue
                g=np.linspace(-c.pupil/2,c.pupil/2,65)
                xx,yy=np.meshgrid(g,g)
                mask=xx*xx+yy*yy <= (c.pupil/2)**2+1e-10
                pts=np.c_[xx[mask],yy[mask]]
                coeff=[float(row[k])/1000 for k in ('a4_at_12mm_um','a6_at_12mm_um')]
                p,front=aim(overlay(build,extra,coeff,c),c,coordinates=pts,path=True,
                            aperture_surface=2 if build.rear else 0)
                if np.any(np.linalg.norm(front-[c.decenter,0.],axis=1)>build.diameter/2): continue
                base,_=aim(reference(target,c.wavelength),c,coordinates=pts,path=True)
                a,b,d,e=analyse(p-base,pts,mask,c.wavelength,g[1]-g[0])
                assert 0<=d<=b+1e-9 and 0<=e<=b+1e-9
                out.append(dict(build=build.name,prescription=label,case=c.name,wavelength_nm=c.wavelength,
                                rms_relative_opd_um=a,ideal_pupil_mtf=b,relative_mtf_fixed=d,relative_mtf_refocus=e))
    with (ROOT/'relative_wavefront.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(out[0]))
        writer.writeheader();writer.writerows(out)
    print(len(out),'full-pupil relative-wavefront comparisons')

if __name__=='__main__':
    run()
