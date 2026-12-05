"""Optimize a matched single-element numerical reference on development views."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from scipy.optimize import lsq_linear

from interface_model import write
from screen import VIEWS, WL, evaluate, geometry, specimens
from freeform_trial import DEVELOPMENT, FRACTIONS, LIMITS, GATE, formatted_stack, merit_vector
from seating_trial import fit_record

FRESH = ((np.inf, 0, 0, 3), (np.inf, 12, 20, 5), (np.inf, 26, 115, 6),
         (np.inf, 34, 155, 6), (325, 0, 0, 5), (325, 14, 50, 3),
         (350, 22, 70, 5), (375, 27, 120, 5), (425, 30, 15, 5),
         (600, 24, 110, 3), (650, 31, 75, 6), (800, 34, 10, 6))


def surfaces(specimen, curves, coeff):
    return [formatted_stack(specimen, curves, wl, coeff) for wl in WL]


def train(task):
    sphere, design = task
    specimen = specimens(sphere)[design]
    curves = specimen.calibrate()
    zero = np.zeros(4)
    base = merit_vector(specimen, curves, zero)
    increments = np.eye(4)*LIMITS*.01
    jacobian = np.column_stack([(merit_vector(specimen, curves, e)-merit_vector(specimen, curves, -e))/.02
                                for e in increments])
    solution = lsq_linear(np.vstack((jacobian, np.eye(4)*.10)), np.r_[-base, zero], bounds=(-1, 1))
    assert solution.success
    results = []
    for fraction in FRACTIONS:
        coeff = fraction*solution.x*LIMITS
        form = surfaces(specimen, curves, coeff)
        shape = geometry(form[1])
        scores = [evaluate(form, specimen.targets, view, 49).get("fixed", float("nan"))
                  for view in DEVELOPMENT]
        if fraction == 0:
            axial = scores[0]
        valid = np.isfinite(scores).all() and shape["minimum_mm"] >= .8 and scores[0]-axial >= -GATE
        objective = .5*(min(scores)+np.median(scores)) if valid else -np.inf
        results.append((coeff, dict(sphere_d=sphere, design=specimen.name, fraction=fraction,
                                    eligible=valid, development_objective=objective,
                                    edge_mm=shape["edge_max_mm"],
                                    **dict(zip(("a4_um", "a6_um", "anisotropic_um", "cross_um"), coeff*1000)))))
    return task, results


def test(task):
    sphere, design, coeff = task
    specimen = specimens(sphere)[design]
    form = surfaces(specimen, specimen.calibrate(), coeff)
    rows = []
    for phase, views in (("previous", VIEWS[:10]), ("new", FRESH)):
        for i, (d, g, a, p) in enumerate(views):
            result = evaluate(form, specimen.targets, (d,g,a,p), 97)
            rows.append(dict(sphere_d=sphere, design=specimen.name, subset=phase, view=i,
                             distance_mm=d, gaze_deg=g, azimuth_deg=a, pupil_mm=p, **result))
    return rows


def main():
    assert len(set(FRESH)) == 12 and not set(FRESH).intersection(DEVELOPMENT + VIEWS)
    with ProcessPoolExecutor(max_workers=5) as pool:
        fitted = list(pool.map(train, product((-5,-9), (3,4,5))))
        write("reference_development.csv", [row for _, rows in fitted for _, row in rows])
        comparison = []
        selection = []
        for sphere in (-5,-9):
            picks = [(i,c,r) for (s,i), rows in fitted if s == sphere for c,r in rows if r["eligible"]]
            design, coeff, record = max(picks, key=lambda x:x[2]["development_objective"])
            selection.append(record)
            comparison.append((sphere, design, coeff))
            comparison.extend((sphere, i, fit_record(specimens(sphere)[i])) for i in (0,2))
        write("reference_selection.csv", selection)
        rows = list(pool.map(test, comparison))
    write("reference_evaluation.csv", [r for group in rows for r in group])


if __name__ == "__main__":
    main()
