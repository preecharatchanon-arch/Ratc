"""Test a small freeform family without fitting the evaluation views."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from scipy.optimize import lsq_linear

from screen import VIEWS, CYLINDER, WL, REAR_Z, PIVOT_Z, PUPIL_Z, specimens, geometry, evaluate, aimed_paths, write
from redesign import at_case, grid
from design import vertex_power
from tolerance import CorrectiveSurface

# New tuples reserved for fitting. Only the 97-point evaluation uses VIEWS.
DEVELOPMENT = ((500, 0, 0, 5), (500, 15, 0, 5), (500, 15, 90, 5),
               (500, 23, 45, 5), (500, 29, 0, 5), (500, 29, 45, 5), (500, 29, 90, 5))
FRACTIONS = (0., .25, .5, 1.)
LIMITS = np.array([.060, .025, .045, .045])  # mm, coefficients normalized at r=12 mm
GATE = .020
EVAL_VIEWS = VIEWS[:10]


def formatted_stack(specimen, curves, wl, coefficients):
    form = specimen.stack(wl, curves)
    surface = replace(form[-1], a4=coefficients[0], a6=coefficients[1])
    return form[:-1] + [CorrectiveSurface(surface, tuple(coefficients[2:]), 0, 0)]


def merit_vector(specimen, curves, coefficients):
    values = []
    for condition in DEVELOPMENT:
        case = at_case(condition, WL[1])
        xy, *_ = grid(33, case.pupil, WL[1])
        surfaces = formatted_stack(specimen, curves, WL[1], coefficients)
        path, _, _ = aimed_paths(surfaces, case, xy, True)
        source = 1000/(case.distance-PIVOT_Z+REAR_Z)
        at_vergence = source - np.array(specimen.targets)
        target = at_vergence/(1+(PUPIL_Z-REAR_Z)*at_vergence/1000)
        x, y = xy.T
        design = np.column_stack((np.ones(len(x)), x, y, x*x/2000, y*y/2000, x*y/1000))
        coef = np.linalg.lstsq(design, path - (xy**2 @ target)/2000, rcond=None)[0]
        values.extend((coef[3], coef[4], np.sqrt(2)*coef[5]))
    return np.array(values)


def trial(config):
    sphere, index = config
    specimen = specimens(sphere)[index]
    curves = specimen.calibrate()
    zero = np.zeros(4)
    base = merit_vector(specimen, curves, zero)
    perturbations = np.eye(4)*LIMITS*.01
    jacobian = np.column_stack([(merit_vector(specimen, curves, e) -
                                 merit_vector(specimen, curves, -e))/.02 for e in perturbations])
    fit = lsq_linear(np.vstack((jacobian, np.eye(4)*.10)), np.r_[-base, zero], bounds=(-1, 1))
    assert fit.success
    assert set(EVAL_VIEWS).isdisjoint(DEVELOPMENT)
    variants = []
    train_rows = []
    for fraction in FRACTIONS:
        coeff = fit.x*LIMITS*fraction
        stacks = [formatted_stack(specimen, curves, wl, coeff) for wl in WL]
        raw = [*stacks[1][:-1], stacks[1][-1].base]
        assert np.allclose([vertex_power(raw,j) for j in (0, 1)], specimen.targets, rtol=0, atol=1e-8)
        g = geometry(stacks[1])
        design_scores = np.array([evaluate(stacks, specimen.targets, v, 49).get("fixed", np.nan)
                                  for v in DEVELOPMENT])
        valid = np.isfinite(design_scores).all() and g["min_spacing_mm"] > 0 and g["minimum_mm"] >= .8
        if fraction == 0:
            assert valid
            baseline_scores = design_scores
        eligible = bool(valid and np.min(design_scores[:1]-baseline_scores[:1]) >= -GATE)
        objective = .5*(min(design_scores)+np.median(design_scores)) if valid else float("nan")
        train_rows.append(dict(sphere_d=sphere, cylinder_d=CYLINDER, design=specimen.name, fraction=fraction,
                               nominal_edge_max_mm=g["edge_max_mm"], aperture_min_thickness_mm=g["minimum_mm"],
                               eligible=eligible, development_objective=objective,
                               development_minimum=min(design_scores),
                               **dict(zip(("a4_um", "a6_um", "anisotropic_um", "cross_um"), coeff*1000))))
        if eligible:
            variants.append((fraction, objective, stacks))
    selected = max(variants, key=lambda p: p[1])
    rows = []
    for fraction, _, stacks in (variants[0], selected):
        for v in EVAL_VIEWS:
            distance, gaze, azimuth, pupil = v
            result = evaluate(stacks, specimen.targets, v, 97)
            rows.append(dict(sphere_d=sphere, cylinder_d=CYLINDER, design=specimen.name, fraction=fraction,
                             distance_mm=distance, gaze_deg=gaze, azimuth_deg=azimuth, pupil_mm=pupil, **result))
    print(sphere, specimen.name, "selected fraction", selected[0], flush=True)
    return train_rows, rows


def main():
    with ProcessPoolExecutor(max_workers=4) as pool:
        outcomes = list(pool.map(trial, product((-5, -9), (0, 2))))
    write("freeform_development.csv", [r for training, _ in outcomes for r in training])
    write("freeform_evaluation.csv", [r for _, evaluation in outcomes for r in evaluation])


if __name__ == "__main__":
    main()
