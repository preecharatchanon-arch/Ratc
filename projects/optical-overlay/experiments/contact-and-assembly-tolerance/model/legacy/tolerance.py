"""V4 mount geometry and phase metrics reused for the V5 tolerance screen."""
from dataclasses import dataclass, replace
from functools import lru_cache
import numpy as np
from scipy.ndimage import map_coordinates
from design import Build, overlay, aim, bundle, Rotated

BUILD = Build('38 mm rear contact', 38, 1.05, .02, 1.46, True)
TARGETS = {'plus2': (2., 2.), 'minus2_cyl_minus1': (-2., -3.)}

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

def stack(extra, coeff, case, mount, build=BUILD):
    nominal = replace(case, decenter=0., retention=mount.retention, axis_error=0., gap_offset=mount.gap)
    s = overlay(build,extra,coeff[:2],nominal)
    base = s[-1]
    a = np.deg2rad(mount.axis)
    transform = np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    dx,dy = np.array([mount.dx,mount.dy])@transform
    local = replace(base,dx=dx,dy=dy,base_c=s[2].cx if dx or dy else 0.)
    free = CorrectiveSurface(local,tuple(coeff[2:]),dx,dy)
    s[-1] = Rotated(free,mount.axis)
    slope = mount.wedge/(build.diameter/2)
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
