"""Screen refractive overlays on a bench with a rotating pupil. Units: mm, D, nm."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import csv
import itertools
import numpy as np
from scipy.optimize import brentq, least_squares
from surface_engine import Surface, trace, vertex_power

ROOT = Path(__file__).resolve().parent
BASE = 80.0
PIVOT_Z = 28.0  # design assumption, 12 mm behind the nominal pupil
PUPIL_LEVER = 12.0
WAVELENGTHS = (486.13, 587.56, 656.27)
BLUE, DESIGN, RED = WAVELENGTHS
AIR = 1.0

@dataclass(frozen=True)
class Build:
    name: str
    diameter: float
    thickness: float
    gap: float
    gap_index: float
    rear: bool = False

@dataclass(frozen=True)
class Case:
    name: str
    field: float
    azimuth: float = 0.
    pupil: float = 4.
    distance: float = np.inf  # measured from centre of rotation
    decenter: float = 0.
    retention: float = 1.
    pupil_shift: float = 0.
    wavelength: float = DESIGN
    axis_error: float = 0.
    gap_offset: float = 0.

BUILDS = (
    Build('V1-sized overlay',24,.55,.02,1.46),
    Build('38 mm conformal',38,1.05,.02,1.46),
    Build('42 mm conformal',42,1.25,.02,1.46),
    Build('42 mm edge-mounted',42,1.25,.25,AIR),
    Build('38 mm rear conformal',38,1.05,.02,1.46,True),
    Build('38 mm rear edge-mounted',38,1.05,.25,AIR,True),
)
CASES = (
    Case('centre',0),
    Case('20 deg',20),
    Case('30 deg',30),
    Case('near 40 cm',20,90,distance=400),
    Case('held 25 deg diagonal',25,45,pupil=5.),
    Case('held 30 deg diagonal wide',30,45,pupil=6.),
    Case('held 30 deg wide shifted',30,0,pupil=6.,pupil_shift=.5),
    Case('held 35 deg wide',35,0,pupil=6.),
    Case('install decentre 0.5 mm',20,0,decenter=.5),
    Case('install 1% residual shape change',20,45,retention=.99),
    Case('install 5% residual shape change',0,0,retention=.95),
    Case('held install combined',24,45,pupil=5.,decenter=.5,retention=.99,pupil_shift=.5,axis_error=2.),
    Case('assembly gap increase 0.05 mm',20,0,gap_offset=.05),
    Case('held 20 deg blue',20,0,wavelength=BLUE),
    Case('held 20 deg red',20,0,wavelength=RED),
    Case('held 30 deg blue',30,0,wavelength=BLUE),
    Case('held 30 deg red',30,0,wavelength=RED),
)

def index(nd, vd, wl):
    """Illustrative two-term Cauchy material constrained by n_d and Abbe V_d."""
    if nd==1.: return nd
    b = (nd-1)/vd/(1/BLUE**2-1/RED**2)
    return nd+b*(1/wl**2-1/DESIGN**2)

@dataclass(frozen=True)
class Rotated:
    """Rotate the surface's optical axes in the x-y plane."""
    surface: Surface
    deg: float
    @property
    def z(self): return self.surface.z
    @property
    def n0(self): return self.surface.n0
    @property
    def n1(self): return self.surface.n1
    def geometry(self, points):
        a=np.deg2rad(self.deg)
        transform=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        s,g=self.surface.geometry(points@transform)
        return s,g@transform.T

def overlay(build,extra,coeff=(0.,0.),case=Case('nominal',0)):
    c=1/BASE
    film=index(1.49,57,case.wavelength)
    carrier=index(1.586,30,case.wavelength)
    layer=index(build.gap_index,50,case.wavelength)
    gap=build.gap+case.gap_offset
    back=1/(BASE-2*(1.586-1)/1.586)
    if build.rear:
        last=Surface(2+gap+build.thickness,back-extra[0],back-extra[1]*case.retention,
                     film,AIR,coeff[0],coeff[1],case.decenter,0.,
                     back if case.decenter else 0.)
        return [Surface(0,c,c,AIR,carrier),Surface(2,back,back,carrier,layer),
                Surface(2+gap,back,back,layer,film),
                Rotated(last,case.axis_error) if case.axis_error else last]
    front=Surface(-gap-build.thickness,c+extra[0],c+extra[1]*case.retention,
                  AIR,film,coeff[0],coeff[1],case.decenter,0.,
                  c if case.decenter else 0.)
    return [Rotated(front,case.axis_error) if case.axis_error else front,
            Surface(-gap,c,c,film,layer),Surface(0,c,c,layer,carrier),
            Surface(2,back,back,carrier,AIR)]

def reference(target,wl=DESIGN):
    def homogeneous(curve,n):
        return [Surface(0,1/BASE,1/BASE,AIR,n),Surface(2,*curve,n,AIR)]
    curve=tuple(brentq(lambda c: vertex_power(homogeneous((c,c),1.49),i)-p,0,.04)
                for i,p in enumerate(target))
    return homogeneous(curve,index(1.49,57,wl))

def calibrate(build,target):
    return tuple(brentq(lambda e: vertex_power(overlay(build,(e,e)),i)-p,-.012,.016)
                 for i,p in enumerate(target))

@lru_cache(maxsize=None)
def bundle(d,rings=6,angles=24):
    ang=2*np.pi*(np.arange(angles)+.5)/angles
    dirs=np.c_[np.cos(ang),np.sin(ang)]
    return np.vstack(([[0.,0.]],*(d/2*np.sqrt((r+.5)/rings)*dirs for r in range(rings))))

def eye(case,rings,coordinates=None):
    a,b=np.deg2rad([case.field,case.azimuth])
    gaze_ray=np.array([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)])
    # Rotate a fixed x-y basis by the same rotation as the pupil.
    lateral=np.array([np.cos(b),np.sin(b),0.])
    side=np.array([-np.sin(b),np.cos(b),0.])
    tangent=np.cos(a)*lateral-np.array([0.,0.,np.sin(a)])
    axes=np.stack((np.cos(b)*tangent-np.sin(b)*side,
                   np.sin(b)*tangent+np.cos(b)*side),axis=1)
    pivot=np.array([-case.pupil_shift,0.,PIVOT_Z])
    centre=pivot-PUPIL_LEVER*gaze_ray
    coords=bundle(case.pupil,rings) if coordinates is None else coordinates
    desired=centre+coords@axes.T
    source=None if np.isinf(case.distance) else pivot-case.distance*gaze_ray
    return gaze_ray,axes,coords,desired,source

def aim(stack,case,rings=6,aperture_surface=0,coordinates=None,path=False):
    gaze,axes,coords,goal,source=eye(case,rings,coordinates)
    start_z=-8.
    xy=goal[:,:2]-(goal[:,2]-start_z)[:,None]*gaze[:2]/gaze[2]
    for _ in range(12):
        origins=np.c_[xy,np.full(len(xy),start_z)]
        if source is None:
            directions=np.repeat(gaze[None,:],len(xy),axis=0)
        else:
            directions=origins-source
            directions/=np.linalg.norm(directions,axis=1)[:,None]
        pos,out=trace(stack,origins,directions)
        t=((goal-pos)@gaze)/(out@gaze)
        residual=pos+t[:,None]*out-goal
        if np.max(np.abs(residual))<2e-7:
            front,_=trace(stack[:aperture_surface+1],origins,directions)
            if path:
                _,_,internal=trace(stack,origins,directions,optical_path=True)
                pre=origins@gaze if source is None else np.linalg.norm(origins-source,axis=1)
                return pre+internal+t,front[:,:2]
            return coords,axes,gaze,out,front[:,:2]
        xy-=residual[:,:2]-residual[:,2,None]*gaze[:2]/gaze[2]
    raise ValueError('Ray aiming did not converge')

def score(stack,case,diameter=None,rings=6,aperture_surface=0):
    coords,axes,gaze,out,front=aim(stack,case,rings,aperture_surface)
    cor=out@gaze
    slopes=(out@axes)/cor[:,None]
    # Ray 0 is the chief ray; use equal-area weights for the annular rays only.
    values=slopes[1:]
    feature=np.c_[np.ones(len(values)),coords[1:]]
    fit=np.linalg.lstsq(feature,values,rcond=None)[0]
    power=-500*(fit[1:]+fit[1:].T)
    rms=1000*np.sqrt(np.mean(np.sum((values-feature@fit)**2,axis=1)))
    # Coverage uses the plan-view corrective aperture; no MTF claim for mixed pupils.
    centre=np.array([case.decenter,0.])
    coverage=1. if diameter is None else np.mean(np.linalg.norm(front[1:]-centre,axis=1)<=diameter/2)
    return power,rms,slopes[0],float(coverage)

def min_thickness(stack,diameter,aperture_surface=0,shift=0.):
    theta=np.linspace(0,2*np.pi,360,endpoint=False)
    rim=diameter/2*np.c_[np.cos(theta),np.sin(theta)]
    xy=np.vstack((rim,bundle(diameter,12,48)))+np.array([shift,0.])
    return float(np.min(stack[aperture_surface+1].geometry(xy)[0]-stack[aperture_surface].geometry(xy)[0]))

def tune(build,extra,target):
    fit_cases=[CASES[i] for i in (0,1,2,3,8,9)]
    fit_cases=[c for c in fit_cases if (c.field<=20 or build.diameter>=38)]
    targets=[score(reference(target,c.wavelength),c)[0] for c in fit_cases]
    def loss(um):
        coeff=um/1000
        errors=[]
        for c,ref in zip(fit_cases,targets):
            try:
                power,rms,_,_=score(overlay(build,extra,coeff,c),c,build.diameter,aperture_surface=2 if build.rear else 0)
            except ValueError:
                errors.extend([5]*5)
                continue
            errors.extend((power-ref).ravel())
            errors.append(.4*rms)
        for c in (CASES[0],CASES[8],CASES[11]):
            edge=min_thickness(overlay(build,extra,coeff,c),build.diameter,2 if build.rear else 0,c.decenter)
            errors.append(4*max(0,.16-edge))
        errors.extend(.002*um)
        return errors
    result=least_squares(loss,np.zeros(2),bounds=([-13.,-4.],[13.,4.]),max_nfev=36,
                         ftol=1e-8,xtol=1e-8)
    return result.x/1000

def run():
    rows=[]
    rx=(('plus2',(2.,2.)),('minus2_cyl_minus1',(-2.,-3.)))
    for label,target in rx:
        for build in BUILDS:
            extra=calibrate(build,target)
            assert np.max(np.abs(np.array([vertex_power(overlay(build,extra),i) for i in (0,1)])-target))<1e-7
            tuned=tune(build,extra,target)
            print(label,build.name,'surface coeff µm',tuned*1000,'centre thickness mm',build.thickness,flush=True)
            for mode,coef in (('uncorrected_profile',np.zeros(2)),('multi_gaze_profile',tuned)):
                for c in CASES:
                    st=overlay(build,extra,coef,c)
                    t=min_thickness(st,build.diameter,2 if build.rear else 0,c.decenter)
                    baseline=reference(target,c.wavelength)
                    ref,ref_rms,ref_chief,_=score(baseline,c)
                    data=dict(build=build.name,diameter_mm=build.diameter,centre_thickness_mm=build.thickness,
                              gap_mm=build.gap+c.gap_offset,prescription=label,profile=mode,case=c.name,
                              field_deg=c.field,azimuth_deg=c.azimuth,pupil_mm=c.pupil,object_distance_mm=c.distance,
                              film_profile_decentre_mm=c.decenter,retention_y=c.retention,axial_rotation_deg=c.axis_error,
                              wavelength_nm=c.wavelength,a4_at_12mm_um=coef[0]*1000,a6_at_12mm_um=coef[1]*1000,
                              min_thickness_mm=t,reference_residual_mrad=ref_rms)
                    try:
                        if t<=0: raise ValueError('Surfaces intersect inside clear aperture')
                        p,rms,chief,coverage=score(st,c,build.diameter,aperture_surface=2 if build.rear else 0)
                        data.update(coverage=coverage,power_x_D=p[0,0],power_y_D=p[1,1],power_cross_D=p[0,1],
                                    worst_meridian_error_D=np.linalg.norm(p-ref,ord=2),residual_mrad=rms,
                                    chief_ray_delta_prism_D=100*np.linalg.norm(chief-ref_chief),
                                    internal_first_pass_loss_pct=100*(1-np.prod([
                                        1-((s.n1-s.n0)/(s.n1+s.n0))**2 for s in st[1:3]])),
                                    status='full pupil' if coverage==1 else 'clipped; optical metrics describe extended profile only')
                    except ValueError as e:
                        data.update(status=str(e))
                    rows.append(data)
    keys=list(dict.fromkeys(itertools.chain.from_iterable(r.keys() for r in rows)))
    with (ROOT/'rotating_pupil_results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__':
    run()
