"""Test moving the complete assembly while preserving distance power at the pupil."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from scipy.optimize import brentq

from recovery import design, stack, Mount, VIEWS, write
from paraxial import vergence
from screen import WL, PUPIL_Z, evaluate, REAR_Z, vertex_power, specimens
from analyze import read
from reference_model import FRESH, surfaces
from seating_trial import STRESS_VIEWS

SHIFTS = (-3., -2., -1., 0., 1., 2., 3.)
FIT_DISTANCE = 325.


def placed(sphere, architecture, shift):
    specimen,_ = design(sphere,architecture)
    forms = [stack(Mount(sphere,architecture,2,0,0.,0.),i) for i in range(3)]
    last_to_pupil = PUPIL_Z-(REAR_Z+shift)
    target = np.asarray(specimen.targets)
    wanted = -target/(1-(PUPIL_Z-REAR_Z)*target/1000)
    actual_vertex = -wanted/(1-last_to_pupil*wanted/1000)
    nominal = forms[1]
    delta = (actual_vertex-np.array([vertex_power([*nominal[:-1],nominal[-1].base],i)
                                    for i in (0,1)]))/(1000*(nominal[-1].n1-nominal[-1].n0))
    moved = []
    for form in forms:
        exit = form[-1]
        rear = replace(exit.base,z=exit.z+shift,cx=exit.base.cx+delta[0],cy=exit.base.cy+delta[1])
        moved.append([*(replace(s,z=s.z+shift) for s in form[:-1]),replace(exit,base=rear)])
    assert np.allclose(vergence(moved[1],np.inf),wanted,rtol=0,atol=1e-10)
    return specimen,moved,actual_vertex


def references():
    result = {}
    for row in read("reference_selection.csv"):
        sphere = int(row["sphere_d"])
        ref = next(s for s in specimens(sphere) if s.name==row["design"])
        coeff = np.asarray([float(row[k]) for k in ("a4_um","a6_um","anisotropic_um","cross_um")])/1000
        result[sphere] = surfaces(ref,ref.calibrate(),coeff)
    return result


def trial(work):
    kind,sphere,architecture,shift,grid=work
    if kind == "reference":
        form = references()[sphere]
        targets = (sphere,sphere-1)
        power_x = sphere
        power_y = sphere-1
    else:
        spec,form,(power_x,power_y) = placed(sphere,architecture,shift)
        targets = spec.targets
    views = {**VIEWS,"near_known":FRESH[4],"far_wide":FRESH[3],
             "distance_wide_check":STRESS_VIEWS[3]}
    rows=[]
    for key,view in views.items():
        rows.append(dict(kind=kind,sphere=sphere,architecture=architecture,shift_mm=shift,
                         grid=grid,view=key,distance_mm=view[0],gaze_deg=view[1],azimuth_deg=view[2],
                         pupil_mm=view[3],exit_power_x_d=power_x,exit_power_y_d=power_y,
                         **evaluate(form,targets,view,grid)))
    return rows


def main():
    selection = []
    checks = []
    reference = references()
    for sphere,architecture in product((-5,-9),(0,2)):
        wanted = np.mean(vergence(reference[sphere][1], FIT_DISTANCE))
        def error(shift):
            return np.mean(vergence(placed(sphere,architecture,shift)[1][1],FIT_DISTANCE))-wanted
        sample = [error(s) for s in SHIFTS]
        if sample[0]*sample[-1] < 0:
            chosen = brentq(error,SHIFTS[0],SHIFTS[-1])
        else:
            chosen = min(SHIFTS,key=lambda s:abs(error(s)))
        selection.append(dict(sphere=sphere,architecture=architecture,selected_mm=chosen,
                              nominal_near_paraxial_error_d=error(0.), selected_near_paraxial_error_d=error(chosen),
                              clipped_at_boundary=chosen in (SHIFTS[0],SHIFTS[-1])))
        checks.extend(("overlay",sphere,architecture,shift,97) for shift in (0.,chosen))
    checks.extend(("reference",sphere,-1,0.,97) for sphere in (-5,-9))
    with ProcessPoolExecutor(max_workers=4) as pool:
        tables=list(pool.map(trial,checks))
    write("vertex_selection.csv",selection)
    write("vertex_evaluation.csv",[r for rows in tables for r in rows])


if __name__ == "__main__":
    main()
