"""Stress the selected high-minus designs with a rigid, filled carrier mismatch."""
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np

from screen import ROOT, VIEWS, WL, CYLINDER, DIAMETER, evaluate, specimens, vertex_power, write
from freeform_trial import formatted_stack

STRESS_VIEWS = (VIEWS[0], VIEWS[2], VIEWS[6], VIEWS[7], VIEWS[8])


def fit_record(specimen):
    with (ROOT/"freeform_development.csv").open() as file:
        eligible = [row for row in csv.DictReader(file)
                    if float(row["sphere_d"]) == specimen.targets[0] and row["design"] == specimen.name
                    and row["eligible"] == "True"]
    selected = max(eligible, key=lambda row: float(row["development_objective"]))
    return np.array([float(selected[k])/1000 for k in ("a4_um", "a6_um", "anisotropic_um", "cross_um")])


def seated(specimen, coefficients, delta, wavelength):
    original = formatted_stack(specimen, specimen.calibrate(), wavelength, coefficients)
    carrier = replace(specimen, front_radius=specimen.front_radius+delta).front(wavelength)[:2]
    rim = np.array([[DIAMETER/2,0.]])
    lift = max(0., (carrier[1].geometry(rim)[0]-original[1].geometry(rim)[0]).item())
    front_patch, exit_patch = original[2:]
    return [*carrier, replace(front_patch, z=front_patch.z+lift),
            replace(exit_patch, base=replace(exit_patch.base, z=exit_patch.z+lift))], lift


def run(task):
    sphere, index, delta = task
    specimen = specimens(sphere)[index]
    coeff = fit_record(specimen)
    formed = [seated(specimen, coeff, delta, wavelength) for wavelength in WL]
    stacks = [form for form, _ in formed]
    actual = [*stacks[1][:-1], stacks[1][-1].base]
    powers = [vertex_power(actual, i) for i in (0, 1)]
    row = dict(design=specimen.name, sphere_d=sphere, cylinder_d=CYLINDER, radius_offset_mm=delta,
               central_lift_um=1000*formed[1][1], vertex_x_d=powers[0], vertex_y_d=powers[1])
    return [dict(row, distance_mm=d, gaze_deg=g, azimuth_deg=a, pupil_mm=p,
                 **evaluate(stacks, specimen.targets, (d,g,a,p), 97))
            for d,g,a,p in STRESS_VIEWS]


def restore_axial_power(config):
    sphere, index, delta = config
    specimen = specimens(sphere)[index]
    coeff = fit_record(specimen)
    stacks = [seated(specimen, coeff, delta, wavelength)[0] for wavelength in WL]
    original = [*stacks[1][:-1], stacks[1][-1].base]
    error = [target-vertex_power(original, i) for i,target in enumerate(specimen.targets)]
    last = original[-1]
    increments = np.array(error)/(1000*(last.n1-last.n0))
    for stack in stacks:
        exit_patch = stack[-1]
        last = exit_patch.base
        stack[-1] = replace(exit_patch, base=replace(last, cx=last.cx+increments[0], cy=last.cy+increments[1]))
    adjusted = [*stacks[1][:-1], stacks[1][-1].base]
    restored = [vertex_power(adjusted, i) for i in (0,1)]
    assert np.allclose(restored, specimen.targets, rtol=0, atol=1e-8)
    row = dict(sphere_d=sphere, cylinder_d=CYLINDER, design=specimen.name, radius_offset_mm=delta,
               original_vertex_x_d=specimen.targets[0]-error[0], restored_vertex_x_d=restored[0],
               original_vertex_y_d=specimen.targets[1]-error[1], restored_vertex_y_d=restored[1])
    return [dict(row, distance_mm=d, gaze_deg=g, azimuth_deg=a, pupil_mm=p,
                 **evaluate(stacks, specimen.targets, (d,g,a,p), 97))
            for d,g,a,p in STRESS_VIEWS]



def check_candidate(config):
    sphere, index = config
    specimen = specimens(sphere)[index]
    coeff = fit_record(specimen)
    stacks = [formatted_stack(specimen, specimen.calibrate(), wl, coeff) for wl in WL]
    row = dict(design=specimen.name, sphere_d=sphere, cylinder_d=CYLINDER)
    return [dict(row, grid=n, distance_mm=d, gaze_deg=g, azimuth_deg=a, pupil_mm=p,
                 **evaluate(stacks, specimen.targets, (d,g,a,p), n))
            for n, (d,g,a,p) in product((97,129), (VIEWS[2], VIEWS[7], VIEWS[10], VIEWS[11]))]


def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        groups = list(pool.map(run, product((-5,-9), (0, 2), (-2, 0, 2))))
        checks = list(pool.map(check_candidate, product((-5,-9), (0,2))))
        recovered = list(pool.map(restore_axial_power, product((-5,-9), (0,2), (-2,2))))
    write("carrier_mismatch.csv", [r for group in groups for r in group])
    write("candidate_stress.csv", [r for group in checks for r in group])
    write("curvature_compensation.csv", [r for group in recovered for r in group])


if __name__ == "__main__":
    main()
