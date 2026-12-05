"""Detachable lens V4: factor tests and supervised optical fit against a synthetic reference."""
from dataclasses import dataclass, replace
from pathlib import Path
from functools import lru_cache
import csv
import math
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from design import Build, Case, WAVELENGTHS, DESIGN, calibrate, overlay, aim, reference, bundle, Rotated

ROOT = Path(__file__).resolve().parent
BUILD = Build('38 mm rear contact', 38, 1.05, .02, 1.46, True)
TARGETS = {'plus2': (2., 2.), 'minus2_cyl_minus1': (-2., -3.)}
CORE = Case('challenge', 24, 45, 5., pupil_shift=.5)

@dataclass(frozen=True)
class Mount:
    dx: float = 0.
    dy: float = 0.
    axis: float = 0.
    retention: float = 1.
    gap: float = 0.
    wedge: float = 0.  # mm of gap change at each edge, in the x direction

@dataclass(frozen=True)
class CorrectiveSurface:
    base: object
    free: tuple
    dx: float
    dy: float

    @property
    def z(self): return self.base.z
    @property
    def n0(self): return self.base.n0
    @property
    def n1(self): return self.base.n1

    def geometry(self, xy):
        z, grad = self.base.geometry(xy)
        x, y = ((xy-[self.dx,self.dy])/12.).T
        a,b = self.free
        z = z + a*(x**4-y**4) + b*(2*x*x*y*y)
        grad = grad + np.c_[4*a*x**3+4*b*x*y*y,-4*a*y**3+4*b*x*x*y]/12.
        return z, grad

@dataclass(frozen=True)
class Wedge:
    surface: object
    slope: float
    @property
    def z(self): return self.surface.z
    @property
    def n0(self): return self.surface.n0
    @property
    def n1(self): return self.surface.n1
    def geometry(self, xy):
        h,g = self.surface.geometry(xy)
        return h+self.slope*xy[:,0],g+[self.slope,0.]

def stack(extra, coeff, case, mount):
    nominal = replace(case, decenter=0., retention=mount.retention, axis_error=0., gap_offset=mount.gap)
    s = overlay(BUILD,extra,coeff[:2],nominal)
    base = s[-1]
    a = np.deg2rad(mount.axis)
    transform = np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    dx,dy = np.array([mount.dx,mount.dy])@transform
    local = replace(base,dx=dx,dy=dy,base_c=s[2].cx if dx or dy else 0.)
    free = CorrectiveSurface(local,tuple(coeff[2:]),dx,dy)
    s[-1] = Rotated(free,mount.axis)
    slope = mount.wedge/(BUILD.diameter/2)
    if slope:
        s[2],s[3]=Wedge(s[2],slope),Wedge(s[3],slope)
    return s

def shape_limits(s):
    ring = bundle(BUILD.diameter,5,20)
    a = np.linspace(0,2*np.pi,120,endpoint=False)
    points = np.vstack((ring,BUILD.diameter/2*np.c_[np.cos(a),np.sin(a)]))
    h = [k.geometry(points)[0] for k in s]
    return float(np.min(h[2]-h[1])), float(np.min(h[3]-h[2]))

@lru_cache(maxsize=None)
def sampling(pupil):
    grid = np.linspace(-pupil/2,pupil/2,65)
    x,y = np.meshgrid(grid,grid)
    mask = x*x+y*y <= (pupil/2)**2+1e-11
    return np.c_[x[mask],y[mask]], mask

def compute(ref,op,xy,mask,wavelength,aperture):
    rest = op-ref
    feat = np.c_[np.ones(len(xy)),xy]
    sol = np.linalg.lstsq(feat,rest,rcond=None)[0]
    fixed = rest-feat@sol
    feat_refocus = np.c_[feat,np.sum(xy*xy,axis=1)]
    best = rest-feat_refocus@np.linalg.lstsq(feat_refocus,rest,rcond=None)[0]
    a=np.arange(4)*np.pi/4
    freq=.33*64*np.stack((np.sin(a),np.cos(a)))
    def mtf(w):
        field = np.zeros(mask.shape,dtype=complex)
        field[mask] = aperture*np.exp(2j*np.pi*w/(wavelength*1e-6))
        psf = np.abs(np.fft.fft2(field,s=(256,256)))**2
        otf = np.abs(np.fft.fft2(psf))
        if otf[0,0]<=0:
            return np.nan
        otf /= otf[0,0]
        return float(np.min(map_coordinates(otf, freq, order=1, mode='grid-wrap', prefilter=False)))
    # These are phase-only MTF scores. A mixed pupil does not receive a score.
    return dict(opd_um=1000*float(np.std(fixed)),prism_delta_approx=100*float(np.linalg.norm(sol[1:])),
                mtf_phase_fixed=mtf(fixed),mtf_phase_refocus=mtf(best),
                mtf_ideal=mtf(np.zeros(len(xy))))

def opd(s,case,xy):
    return aim(s,case,coordinates=xy,path=True,aperture_surface=2)

def fit(target,extra,seed):
    nominal = [
        Case('fit centre',0), Case('fit near',18,90,4.,distance=400),
        Case('fit X',19,0,4.), Case('fit Y',22,90,5.),
        Case('fit diag',19,45,5.), Case('fit diagonal wide',27,45,5.),
        Case('fit other diag',25,135,5.,wavelength=WAVELENGTHS[0]),
        Case('fit red',20,60,5.,wavelength=WAVELENGTHS[-1]),
    ]
    cases = [(c,Mount()) for c in nominal]
    cases += [(nominal[1],Mount(dx=.25,axis=.75,retention=.995)),
              (nominal[3],Mount(dy=.25,axis=-.75,wedge=.008)),
              (nominal[5],Mount(dx=-.25,dy=.15,axis=-.75,retention=.995))]
    rows=[]
    for c, m in cases:
        xy=bundle(c.pupil,3,16)[1:]
        feat=np.c_[np.ones(len(xy)),xy]
        b,_=aim(reference(target,c.wavelength),c,coordinates=xy,path=True)
        rows.append((c,m,xy,feat,b))
    def residual(coeff_um):
        coeff=coeff_um/1000
        err=[]
        for c,m,xy,f,b in rows:
            op,_=opd(stack(extra,coeff,c,m),c,xy)
            dv=op-b
            w=dv-f@np.linalg.lstsq(f,dv,rcond=None)[0]
            err.extend(1000*w/np.sqrt(len(xy)))
        # Penalize large freeform departures; no choice of threshold uses held cases.
        err.extend(.002*coeff_um)
        return err
    fit=least_squares(residual,np.r_[seed*1000,0.,0.], bounds=([-9.,-4.,-5.,-5.],[9.,4.,5.,5.]),
                      ftol=1e-7,xtol=1e-7,max_nfev=25)
    print('fit status',fit.status,'cost',fit.cost,'coeff µm',fit.x,flush=True)
    return fit.x/1000

def run():
    src=list(csv.DictReader((ROOT/'rotating_pupil_baseline.csv').open()))
    all_rows=[]
    base_cases=[
        Case('centre',0), Case('near 40 cm',17,115,5.,distance=400),
        Case('diagonal 26 deg',26,58,5.5), Case('diagonal 30 deg wide',30,45,6.),
        Case('alternate diagonal 30 deg',30,125,6.,pupil_shift=.25),
        Case('diagonal 22 deg blue',22,37,5.,wavelength=WAVELENGTHS[0]),
        Case('diagonal 22 deg red',22,37,5.,wavelength=WAVELENGTHS[-1]),
    ]
    challenges=[('nominal',Mount()),('X shift 0.5 mm',Mount(dx=.5)),('Y shift 0.5 mm',Mount(dy=.5)),
                ('axis 2 deg',Mount(axis=2)),('shape 1%',Mount(retention=.99)),
                ('shape 5%',Mount(retention=.95)),('gap +0.05 mm',Mount(gap=.05)),
                ('wedge 10 um edge',Mount(wedge=.010)),('combined V3',Mount(.5,0.,2.,.99)),
                ('keyed example',Mount(.20,.10,.75,.995,0.,.006))]
    envelope=[]
    for axis in (.25,.5,.75,1.,1.5,2.,3.,5.):envelope.append((f'sweep axis {axis}',Mount(axis=axis)))
    for shift in (.125,.25,.375,.5,.75,1.):envelope.append((f'sweep X shift {shift}',Mount(dx=shift)))
    for retention in (.999,.995,.99,.98,.95):envelope.append((f'sweep shape {retention}',Mount(retention=retention)))
    specs=[(c,'nominal',Mount()) for c in base_cases]+[(CORE,label,m) for label,m in challenges+envelope]
    for label,target in TARGETS.items():
        extra=calibrate(BUILD,target)
        v3=next(r for r in src if r['prescription']==label and r['build']=='38 mm rear conformal'
                and r['profile']=='multi_gaze_profile')
        seed=np.array([float(v3[k])/1000 for k in ('a4_at_12mm_um','a6_at_12mm_um')])
        fitted=fit(target,extra,seed)
        for pname,coeff in [('V3 radial',np.r_[seed,0.,0.]),('V4 freeform',fitted)]:
            for c,test,m in specs:
                pts,mask=sampling(c.pupil)
                s=stack(extra,coeff,c,m)
                g,thick=shape_limits(s)
                row=dict(rx=label,profile=pname,case=c.name,test=test,field_deg=c.field,azimuth_deg=c.azimuth,
                         pupil_mm=c.pupil,wl_nm=c.wavelength,dx_mm=m.dx,dy_mm=m.dy,axis_deg=m.axis,
                         retention=m.retention,gap_extra_mm=m.gap,wedge_edge_mm=m.wedge,
                         a4_um=coeff[0]*1000,a6_um=coeff[1]*1000,xy4_aniso_um=coeff[2]*1000,
                         xy4_cross_um=coeff[3]*1000,min_gap_mm=g,min_optic_mm=thick)
                try:
                    if g<=0 or thick<=0: raise ValueError('Non-positive thickness')
                    base,_=aim(reference(target,c.wavelength),c,coordinates=pts,path=True)
                    op,footprint=opd(s,c,pts)
                    # Corrective optical profile translation; clear-region registration follows it.
                    clip=np.linalg.norm(footprint-[m.dx,m.dy],axis=1)>BUILD.diameter/2
                    row['coverage']=float(np.mean(~clip))
                    if np.any(clip):
                        raise ValueError('Mixed pupil: phase score withheld')
                    row.update(compute(base,op,pts,mask,c.wavelength,~clip))
                    row['status']='ok'
                except ValueError as exc:
                    row['status']=str(exc)
                all_rows.append(row)
    keys=list(dict.fromkeys(k for r in all_rows for k in r))
    with (ROOT/'mounting_tolerances.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=keys)
        writer.writeheader();writer.writerows(all_rows)

if __name__=='__main__':
    run()
