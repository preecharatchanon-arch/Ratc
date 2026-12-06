"""Screen spherical spectacle overlays as controlled laboratory specimens."""
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import lsq_linear

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "high-minus-feasibility"))
from screen import Specimen, WL, REAR_Z, PUPIL_Z, PIVOT_Z, evaluate, grid, at_case, aimed_paths, vertex_power

# Distances are from the eye pivot. All modeled powers are spherical.
DEVELOPMENT = ((np.inf,0,3),(440,0,5),(350,13,4),(np.inf,20,5),(420,24,5),(600,28,5))
EVALUATION = (
    ("far axial", np.inf,0,5), ("far large pupil",np.inf,0,6), ("near axial",330,0,5),
    ("near small pupil",350,0,3), ("near 17 deg",400,17,5), ("far 21 deg",np.inf,21,5),
    ("near 24 deg",360,24,5), ("far 25 deg",np.inf,25,5),
    ("near 28 deg",390,28,5), ("near 30 deg",350,30,6),
)
DIAMETERS = (30,34,38)
SPHERES = (-2,-3)
QUALITY_FLOOR = -.03
COEFF_LIMITS = np.array([14., 6.])/1000
TRIAL_GRIDS = (97,129)
ARCHITECTURES = {
    "silicone": (1.414, 50.4),
    "rigid_control": (1.49, 57.),
    "reference": (1.49, 57.),
}


def device(power, kind, radius=80.):
    index, abbe = ARCHITECTURES[kind]
    return Specimen(kind,(power,power),None if kind=="reference" else 0.,radius,index,abbe)


def form(specimen, coeff=(0.,0.)):
    result = []
    curves=specimen.calibrate()
    for wl in WL:
        stack=specimen.stack(wl,curves)
        stack[-1]=replace(stack[-1],a4=coeff[0],a6=coeff[1])
        result.append(stack)
    return result


def view(distance,gaze,pupil):
    # Spherical profiles are rotationally symmetric at nominal alignment.
    return distance,gaze,0.,pupil


def optical(stacks, power, condition, n, diameter=38., decenter=0.):
    return evaluate(stacks,(power,power),condition,n,diameter=diameter,aperture_center=(decenter,0.))


def merit(specimen, coeff):
    green = form(specimen,coeff)[1]
    metrics=[]
    for condition in DEVELOPMENT:
        d,g,p = condition
        xy, *_=grid(33,p,WL[1])
        path, covered, _=aimed_paths(green,at_case(view(*condition),WL[1]),xy,True)
        assert covered.all()
        source=0 if np.isinf(d) else 1000/(d-PIVOT_Z+REAR_Z)
        power=source-specimen.targets[0]
        target=power/(1+(PUPIL_Z-REAR_Z)*power/1000)
        x,y=xy.T
        terms=np.column_stack((np.ones(len(x)),x,y,x*x/2000,y*y/2000))
        h=np.linalg.lstsq(terms,path-target*np.sum(xy**2,axis=1)/2000,rcond=None)[0][3:]
        metrics.extend(h)
    return np.asarray(metrics)


def fit(task):
    power, kind, radius=task
    d=device(power,kind,radius)
    base=merit(d,np.zeros(2))
    steps=np.eye(2)*COEFF_LIMITS*.02
    jac=np.column_stack([(merit(d,x)-merit(d,-x))/.04 for x in steps])
    solution=lsq_linear(np.vstack((jac,np.eye(2)*.10)),np.r_[-base,0.,0.],bounds=(-1,1))
    assert solution.success
    rows=[]
    for step in (0.,.25,.50,.75,1.):
        coeff=solution.x*COEFF_LIMITS*step
        stacks=form(d,coeff)
        scores=np.array([optical(stacks,power,view(*condition),49).get("fixed",np.nan)
                         for condition in DEVELOPMENT])
        if step == 0:
            axial=scores[:2]
        eligible=np.isfinite(scores).all() and min(scores[:2]-axial)>=QUALITY_FLOOR
        rows.append(dict(sphere_d=power,design=kind,front_radius_mm=radius,step=step,
                         a4_mm=coeff[0],a6_mm=coeff[1],eligible=eligible,
                         development_minimum=scores.min(),development_median=np.median(scores),
                         merit=(scores.min()+np.median(scores))/2))
    return rows


def geometry(stack, diameter):
    x=np.linspace(0,diameter/2,721)
    coords=np.column_stack((x,np.zeros_like(x)))
    height=[s.geometry(coords)[0] for s in stack]
    thickness=height[-1]-height[-2]
    assert np.isfinite(thickness).all() and thickness.min() > 0
    assert (np.diff(height,axis=0)>0).all()
    return dict(center_mm=thickness[0],edge_mm=thickness[-1],min_mm=thickness.min(),
                total_stack_edge_mm=height[-1][-1]-height[0][-1])


def compare(row):
    power,kind,radius,coeff = from_record(row)
    stacks=form(device(power,kind,radius),coeff)
    assert np.allclose([vertex_power(stacks[1],i) for i in (0,1)],power,rtol=0,atol=1e-9)
    apertures=(38,) if kind=="reference" else DIAMETERS
    rows=[]
    for aperture,n,(label,d,g,p) in product(apertures,TRIAL_GRIDS,EVALUATION):
        geom=geometry(stacks[1],aperture)
        result=optical(stacks,power,view(d,g,p),n,aperture)
        rows.append(dict(sphere_d=power,design=kind,diameter_mm=aperture,grid=n,
                         view=label,distance_mm=d,gaze_deg=g,pupil_mm=p,**geom,**result))
    return rows


def from_record(row):
    return int(row["sphere_d"]),row["design"],float(row["front_radius_mm"]), (
        float(row["a4_mm"]),float(row["a6_mm"]))


def read(name):
    with (ROOT/name).open() as stream:
        return list(csv.DictReader(stream))


def write(name,rows):
    with (ROOT/name).open("w",newline="") as stream:
        out=csv.DictWriter(stream,list(dict.fromkeys(k for r in rows for k in r)),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def main():
    fitting=[(p,k,80.) for p,k in product(SPHERES,("silicone","rigid_control"))]
    fitting.extend((p,"reference",r) for p,r in product(SPHERES,(85.,120.,170.)))
    assert not (set(DEVELOPMENT) & {r[1:] for r in EVALUATION})
    with ProcessPoolExecutor(max_workers=5) as pool:
        fitted=[r for g in pool.map(fit,fitting) for r in g]
        frozen=[max((r for r in fitted if r["design"]==k and r["sphere_d"]==p and r["eligible"]),
                    key=lambda r:r["merit"]) for p,k in product(SPHERES,ARCHITECTURES)]
        write("fit.csv",fitted)
        write("frozen.csv",frozen)
        scores=[r for g in pool.map(compare,frozen) for r in g]
    write("evaluation.csv",scores)


if __name__ == "__main__":
    main()
