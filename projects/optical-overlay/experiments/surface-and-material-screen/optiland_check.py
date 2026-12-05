"""An independent Optiland-based real-ray and optical-path cross-check."""
from dataclasses import replace
from importlib.metadata import version
import numpy as np
from scipy.optimize import root
from optiland.coordinate_system import CoordinateSystem
from optiland.geometries.newton_raphson import NewtonRaphsonGeometry
from optiland.rays.real_rays import RealRays
import csv
from redesign import ROOT, ORIGINAL, LOW_DISPERSION, CASE, Design, shape, save
from design import aim, eye


class PortedSag(NewtonRaphsonGeometry):
    def __init__(self, cx, cy, a4, a6, aniso, cross):
        super().__init__(CoordinateSystem(),1/cx)
        self.cx,self.cy = cx,cy
        self.a4,self.a6,self.aniso,self.cross = a4,a6,aniso,cross

    def sag(self,x=0.,y=0.):
        X,Y=x/12,y/12
        rho=X**2+Y**2
        q=np.sqrt(1-(self.cx*x)**2-(self.cy*y)**2)
        conic=(self.cx*x*x+self.cy*y*y)/(1+q)
        return conic+self.a4*rho**2+self.a6*rho**3+self.aniso*(X**4-Y**4)+2*self.cross*X**2*Y**2

    def _surface_normal(self,x,y):
        h=.00001
        gx=(self.sag(x+h,y)-self.sag(x-h,y))/(2*h)
        gy=(self.sag(x,y+h)-self.sag(x,y-h))/(2*h)
        n=np.sqrt(1+gx**2+gy**2)
        return -gx/n,-gy/n,1/n


def port(s):
    if hasattr(s,"surface"):
        assert s.deg==0
        free=s.surface.free
        a=s.surface.base
    else:
        a,free=s,(0.,0.)
    assert a.dx==a.dy==a.base_c==0
    return PortedSag(a.cx,a.cy,a.a4,a.a6,*free),a


def trace_to_pupil(form,case,coords):
    g,axes,_,target,source=eye(case,1,coords)
    start_z=-8.
    n=len(coords)
    geo=[port(s) for s in form]
    z0=np.full(n,start_z)
    wavelength=np.full(n,case.wavelength*.001)

    def traced(xy):
        origin=np.column_stack((xy.reshape(-1,2),z0))
        direction=np.broadcast_to(g,origin.shape).copy() if source is None else origin-source
        direction/=np.linalg.norm(direction,axis=1)[:,None]
        path=origin@g if source is None else np.linalg.norm(origin-source,axis=1)
        rays=RealRays(*origin.T,*direction.T,np.ones(n),wavelength)
        footprint=None
        for i,(geometry,s) in enumerate(geo):
            rays.z=rays.z-s.z
            t=geometry.distance(rays)
            assert np.all(np.isfinite(t)) and np.min(t)>=-1e-8
            rays.x=rays.x+t*rays.L
            rays.y=rays.y+t*rays.M
            rays.z=rays.z+t*rays.N
            normals=geometry.surface_normal(rays)
            rays.refract(*normals,s.n0,s.n1)
            rays.z=rays.z+s.z
            path+=s.n0*t
            if i==2:
                footprint=np.column_stack((rays.x,rays.y))
        last=np.column_stack((rays.x,rays.y,rays.z))
        d=np.column_stack((rays.L,rays.M,rays.N))
        t=((target-last)@g)/(d@g)
        pupil=last+t[:,None]*d
        return (pupil-target)@axes,path+t,d,footprint

    start=(target-(target[:,2]-start_z)[:,None]*g/g[2])[:,:2]
    sol=root(lambda xy:traced(xy)[0].ravel(),start.ravel(),tol=1e-9)
    residual,paths,dirs,footprint=traced(sol.x)
    assert np.max(abs(residual))<1e-8
    return paths,dirs,footprint


def main():
    x=np.arange(12)*np.pi/6
    coords=np.vstack(([0,0],2.4*np.column_stack((np.cos(x),np.sin(x)))))
    with (ROOT/"candidates.csv").open() as f:
        eligible=[r for r in csv.DictReader(f) if r["eligible"]=="True"]
    selected=max(eligible,key=lambda r:round(float(r["selection_score"]),8))
    build=ORIGINAL if selected["candidate"].startswith("original_") else LOW_DISPERSION
    coeff=np.array([float(selected[key])/1000 for key in ("a4_um","a6_um","aniso_um","cross_um")])
    curves=tuple(float(selected[key]) for key in ("extra_x_mm_inverse","extra_y_mm_inverse"))
    design=Design(selected["candidate"],build,curves,coeff)
    rows=[]
    for name,distance,gaze,wl in (("axial",400,0,587.56),("primary",400,17,587.56),
                                   ("wide",400,30,656.27),("far_blue",np.inf,30,486.13)):
        case=replace(CASE,distance=distance,field=gaze,wavelength=wl)
        form=shape(design,case)
        optical_path,direct,footprint=trace_to_pupil(form,case,coords)
        base_path,base_foot=aim(form,case,coordinates=coords,path=True,aperture_surface=2)
        _,_,_,base_ray,_=aim(form,case,coordinates=coords)
        path_error=np.max(abs(optical_path-base_path))
        vector_error=np.max(abs(direct-base_ray))
        footprint_error=np.max(abs(footprint-base_foot))
        assert path_error<1e-6 and vector_error<1e-7 and footprint_error<1e-6
        rows.append(dict(case=name,candidate=design.name,rays=len(coords),optiland=version("optiland"),
                         max_path_diff_mm=path_error,max_direction_diff=vector_error,
                         max_footprint_diff_mm=footprint_error))
        print(rows[-1],flush=True)
    save("optiland_crosscheck.csv",rows)

if __name__=="__main__":
    main()
