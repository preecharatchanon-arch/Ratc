"""Select a bench spacer from first-order vergence and verify it with rays."""
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from scipy.optimize import brentq

from prototype import (ROOT, SPHERES, DIAMETERS, EVALUATION, TRIAL_GRIDS, WL, REAR_Z, PUPIL_Z,
                       evaluate, view, device, form, geometry, from_record, read, write, vertex_power)
sys.path.insert(0,str(ROOT.parent/"design-recovery"))
from paraxial import vergence

FIT_DISTANCE = 375.
SHIFTS = (-5.,0.)


def placed(stacks, power, shift):
    wanted = -power/(1-(PUPIL_Z-REAR_Z)*power/1000)
    spacing = PUPIL_Z-REAR_Z-shift
    needed_power = -wanted/(1-spacing*wanted/1000)
    last = stacks[1][-1]
    increment = (needed_power-vertex_power(stacks[1],0))/(1000*(last.n1-last.n0))
    shifted=[]
    for stack in stacks:
        last = stack[-1]
        shifted.append([*(replace(s,z=s.z+shift) for s in stack[:-1]),
                        replace(last,z=last.z+shift,cx=last.cx+increment,cy=last.cy+increment)])
    assert np.max(abs(vergence(shifted[1],np.inf)-wanted)) < 1e-10
    return shifted


def select(power,kind,stacks,reference):
    target=np.mean(vergence(reference[1],FIT_DISTANCE))
    def error(shift):
        return np.mean(vergence(placed(stacks,power,shift)[1],FIT_DISTANCE))-target
    ends=[error(x) for x in SHIFTS]
    chosen=brentq(error,*SHIFTS) if ends[0]*ends[1]<0 else min(SHIFTS,key=lambda x:abs(error(x)))
    return dict(sphere_d=power,design=kind,shift_mm=chosen,
                assembly_vertex_d=vertex_power(placed(stacks,power,chosen)[1],0),
                objective_distance_mm=FIT_DISTANCE,unshifted_vergence_error_d=error(0.),
                shifted_vergence_error_d=error(chosen))


def trial(row):
    selection, config=row
    power,kind,radius,coeff=from_record(config)
    shift=float(selection["shift_mm"])
    model=placed(form(device(power,kind,radius),coeff),power,shift)
    rows=[]
    for aperture,n,(label,d,g,p) in product(DIAMETERS,TRIAL_GRIDS,EVALUATION):
        geom=geometry(model[1],aperture)
        result=evaluate(model,(power,power),view(d,g,p),n,diameter=aperture)
        rows.append(dict(sphere_d=power,design=kind,shift_mm=shift,diameter_mm=aperture,
                         grid=n,view=label,distance_mm=d,gaze_deg=g,pupil_mm=p,**geom,**result))
    return rows


def main():
    configs=read("frozen.csv")
    references={}
    for r in configs:
        if r["design"]=="reference":
            p,k,radius,c=from_record(r)
            references[p]=form(device(p,k,radius),c)
    jobs=[]
    for r in configs:
        p,k,radius,c=from_record(r)
        if k=="reference":
            continue
        chosen=select(p,k,form(device(p,k,radius),c),references[p])
        jobs.append((chosen,r))
    write("spacer_selection.csv",[r for r,_ in jobs])
    with ProcessPoolExecutor(max_workers=5) as pool:
        write("spacer_evaluation.csv",[x for rows in pool.map(trial,jobs) for x in rows])


if __name__=="__main__":
    main()
