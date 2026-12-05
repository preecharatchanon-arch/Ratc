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
