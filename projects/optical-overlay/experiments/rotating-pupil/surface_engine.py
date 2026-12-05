"""Numerical design screen for a detachable refractive lens, in mm and diopters."""
from dataclasses import dataclass
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import least_squares, brentq

FILM_N, FILM_T, CARRIER_N, CARRIER_T, GAP_N, GAP_T = 1.49, .55, 1.586, 2., 1.46, .02
BASE = 80.
PUPIL_Z = 16.
ROOT = Path(__file__).resolve().parent

@dataclass(frozen=True)
class Surface:
    z: float
    cx: float
    cy: float
    n0: float
    n1: float
    a4: float = 0.  # mm of departure at radius 12 mm
    a6: float = 0.
    dx: float = 0.
    dy: float = 0.
    base_c: float = 0.  # when shifted, move only the optical correction, not the carrier shape

    def geometry(self, xy):
        local = xy - [self.dx,self.dy]
        h, grad = self._sag(local)
        if self.base_c:
            base = Surface(0,self.base_c,self.base_c,self.n0,self.n1)
            h0,g0 = base._sag(local)
            h1,g1 = base._sag(xy)
            h = h-h0+h1
            grad = grad-g0+g1
        return self.z+h, grad

    def _sag(self, xy):
        x,y = xy.T
        r2 = x*x+y*y
        q = np.sqrt(1-(self.cx*x)**2-(self.cy*y)**2)
        num = self.cx*x*x+self.cy*y*y
        den = 1+q
        h = num/den+self.a4*(r2/144)**2+self.a6*(r2/144)**3
        term = 2*self.a4*r2/144**2+3*self.a6*r2*r2/144**3
        gx = 2*self.cx*x/den+num*self.cx**2*x/(q*den**2)+2*x*term
        gy = 2*self.cy*y/den+num*self.cy**2*y/(q*den**2)+2*y*term
        return h, np.column_stack((gx,gy))

def trace(stack, origins, directions, optical_path=False):
    pos, ray = origins.copy(), directions.copy()
    opl = np.zeros(len(pos)) if optical_path else None
    for s in stack:
        t = (s.z-pos[:,2])/ray[:,2]
        for _ in range(7):
            points = pos+t[:,None]*ray
            z, grad = s.geometry(points[:,:2])
            error = points[:,2]-z
            t -= error/(ray[:,2]-np.sum(grad*ray[:,:2],axis=1))
        if optical_path:
            opl += s.n0*t
        pos = pos+t[:,None]*ray
        z,grad = s.geometry(pos[:,:2])
        if not np.all(np.isfinite(pos)) or np.max(np.abs(pos[:,2]-z))>1e-7 or np.min(t)<-1e-8:
            raise ValueError('A ray missed the surface or surfaces overlapped at a ray intersection.')
        normal = np.column_stack((-grad,np.ones(len(pos))))
        normal /= np.linalg.norm(normal,axis=1)[:,None]
        cos = np.sum(normal*ray,axis=1)
        transverse = s.n0/s.n1*(ray-cos[:,None]*normal)
        arg = 1-np.sum(transverse**2,axis=1)
        if np.min(arg)<0:
            raise ValueError('Total internal reflection.')
        ray = transverse+np.sqrt(arg)[:,None]*normal
    return (pos,ray,opl) if optical_path else (pos,ray)

def vertex_power(stack, direction):
    height, momentum = 1., 0.
    for i,s in enumerate(stack):
        if i:
            height += (s.z-stack[i-1].z)*momentum/s.n0
        c = s.cx if direction==0 else s.cy
        momentum -= (s.n1-s.n0)*c*height
    return -1000*momentum/height

def film_stack(extra, radius=BASE, departure=(0.,0.), shift=(0.,0.), retain=(1.,1.)):
    c = 1/radius
    back = 1/(radius-CARRIER_T*(CARRIER_N-1)/CARRIER_N)
    return [
        Surface(-FILM_T-GAP_T,c+extra[0]*retain[0],c+extra[1]*retain[1],1,FILM_N,*departure,*shift,base_c=c if any(shift) else 0.),
        Surface(-GAP_T,c,c,FILM_N,GAP_N),
        Surface(0,c,c,GAP_N,CARRIER_N),
        Surface(CARRIER_T,back,back,CARRIER_N,1)
    ]

def reference_stack(target):
    # Smooth, homogeneous meniscus with the same front-base radius.
    def stack(c):
        return [Surface(0,1/BASE,1/BASE,1,FILM_N),
                Surface(CARRIER_T,*c,FILM_N,1)]
    back = tuple(brentq(lambda c: vertex_power(stack((c,c)),i)-p,0,.04) for i,p in enumerate(target))
    return stack(back)

def fit_extra(target):
    return tuple(brentq(lambda c: vertex_power(film_stack((c,c)),i)-p,-.010,.020) for i,p in enumerate(target))

def pupil_bundle(diameter, rings=3):
    angles = (np.arange(12)+.5)*np.pi/6
    circle = np.column_stack((np.cos(angles),np.sin(angles)))
    # Equal-area annuli represented by their mid-area radii.
    return np.vstack(([[0.,0.]],*(diameter/2*np.sqrt((k+.5)/rings)*circle for k in range(rings))))

def power_at_field(stack, field, pupil, azimuth=0.):
    ang, az = np.deg2rad([field,azimuth])
    incoming = np.array([np.sin(ang)*np.cos(az),np.sin(ang)*np.sin(az),np.cos(ang)])
    rays = np.repeat(incoming[None,:],len(pupil),axis=0)
    start_z = -6.
    xy = pupil-(PUPIL_Z-start_z)*incoming[:2]/incoming[2]
    for _ in range(7):
        pos, out = trace(stack,np.column_stack((xy,np.full(len(xy),start_z))),rays)
        at_pupil = pos+(PUPIL_Z-pos[:,2])[:,None]*out/out[:,2,None]
        error = at_pupil[:,:2]-pupil
        if np.max(np.abs(error))<2e-7:
            break
        xy -= error
    if np.max(np.abs(error))>=2e-7:
        raise ValueError('Ray aiming did not converge.')
    chief = out[0]
    h = np.array([chief[2],0.,-chief[0]])
    h /= np.linalg.norm(h)
    v = np.cross(chief,h)
    axes = np.stack((h,v),axis=1)
    rel = at_pupil-at_pupil[0]
    at_chief_plane = rel-(rel@chief)[:,None]*out/(out@chief)[:,None]
    coords = at_chief_plane@axes
    slopes = (out@axes)/(out@chief)[:,None]
    features = np.column_stack((np.ones(len(coords)),coords))
    fit = np.linalg.lstsq(features,slopes,rcond=None)[0]
    power = -1000*fit[1:,:].T
    power = (power+power.T)/2
    rms = 1000*np.sqrt(np.mean(np.sum((slopes-features@fit)**2,axis=1)))
    return power,rms,chief

def min_film_thickness(stack):
    xy = pupil_bundle(24,8)
    theta = np.linspace(0,2*np.pi,180)
    xy = np.vstack((xy,12*np.column_stack((np.cos(theta),np.sin(theta)))))
    return float(np.min(stack[1].geometry(xy)[0]-stack[0].geometry(xy)[0]))

CASES = [
    ('nominal_0',0,0,4,80,0,1,1),
    ('nominal_10',10,0,4,80,0,1,1),
    ('nominal_20',20,0,4,80,0,1,1),
    ('radius_65_0',0,0,4,65,0,1,1),
    ('radius_65_20',20,0,4,65,0,1,1),
    ('radius_95_20',20,0,4,95,0,1,1),
    ('decenter_2_20',20,0,4,80,2,1,1),
    ('retention_99_20',20,0,4,80,0,1,.99),
    ('retention_95_0',0,0,4,80,0,1,.95),
    ('retention_90_0',0,0,4,80,0,1,.90),
    ('check_15_az45',15,45,5,80,1,1,.99),
    ('check_25_az45',25,45,5,80,1,1,.99),
    ('check_25_radius_65',25,45,5,65,1,1,.99),
    ('check_30_az90',30,90,6,80,1,1,.99),
    ('decenter_2_0',0,0,4,80,2,1,1)
]

def evaluate(extra, coeff, case):
    _,field,az,diameter,radius,shift,rx,ry=case
    stack=film_stack(extra,radius,coeff,(shift,0),(rx,ry))
    return power_at_field(stack,field,pupil_bundle(diameter),az)

def optimize(extra, ref, cases):
    refs=[power_at_field(ref,c[1],pupil_bundle(c[3]),c[2])[0] for c in cases]
    def residual(coeff_um):
        coeff = coeff_um/1000
        errors=[]
        for c,ref_p in zip(cases,refs):
            p,rms,_ = evaluate(extra,coeff,c)
            errors.extend((p-ref_p).ravel())
            errors.append(.15*rms)  # 0.15 D per mrad, an engineering weight
        errors.extend(.001*coeff_um)
        return errors
    return least_squares(residual, np.zeros(2),bounds=([-18,-12],[18,12]),
                         diff_step=1e-3,ftol=1e-8,xtol=1e-8).x/1000

def run():
    rows=[]
    for name,target in [('plus2',(2.,2.)),('minus2_cyl_minus1',(-2.,-3.))]:
        extra=fit_extra(target)
        ref=reference_stack(target)
        nominal=film_stack(extra)
        assert np.allclose([vertex_power(nominal,i) for i in range(2)],target,atol=1e-7)
        p,_,_=power_at_field(nominal,0,pupil_bundle(.025))
        assert np.allclose(np.diag(p),np.array(target)/(1-(PUPIL_Z-CARRIER_T)/1000*np.array(target)),atol=.003)
        coeffs=[('sphere_or_toric',(0.,0.))]
        if name=='plus2': coeffs.append(('v1_center_profile',(-.004556782219,0.)))
        fit=[CASES[i] for i in [0,1,2,7]]
        coeffs.append(('fit_one_carrier',tuple(optimize(extra,ref,fit))))
        coeffs.append(('fit_several_carriers',tuple(optimize(extra,ref,fit+CASES[3:6]))))
        for label,coeff in coeffs:
            min_t=min_film_thickness(film_stack(extra,departure=coeff))
            print(name,label,'departures µm',np.array(coeff)*1000,'min mm',min_t)
            for case in CASES:
                result,rms,chief=evaluate(extra,coeff,case)
                control,ref_rms,ref_chief=power_at_field(ref,case[1],pupil_bundle(case[3]),case[2])
                prism_delta=100*np.linalg.norm(np.cross(chief,ref_chief))/np.dot(chief,ref_chief)
                power_error=np.linalg.norm(result-control,ord=2)
                stress_stack=film_stack(extra,case[4],coeff,(case[5],0),case[6:])
                stress_t=min_film_thickness(stress_stack)
                if stress_t <= 0: raise ValueError(f'Surfaces intersect in {label}/{case[0]}')
                rows.append(dict(prescription=name,design=label,case=case[0],field_deg=case[1],azimuth_deg=case[2],
                    pupil_mm=case[3],carrier_radius_mm=case[4],correction_decenter_mm=case[5],
                    corrective_curvature_x_scale=case[6],corrective_curvature_y_scale=case[7],
                    front_radius_x_nominal_mm=1/(1/BASE+extra[0]),front_radius_y_nominal_mm=1/(1/BASE+extra[1]),
                    a4_at_12mm_um=1000*coeff[0],a6_at_12mm_um=1000*coeff[1],
                    min_nominal_thickness_mm=min_t,min_case_thickness_mm=stress_t,power_x_D=result[0,0],power_y_D=result[1,1],
                    cross_power_D=result[0,1],reference_x_D=control[0,0],reference_y_D=control[1,1],
                    reference_cross_D=control[0,1],worst_meridian_delta_D=power_error,
                    residual_mrad=rms,reference_residual_mrad=ref_rms,chief_ray_delta_prism_D=prism_delta))
    with (ROOT/'field_sweep.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__':
    run()
