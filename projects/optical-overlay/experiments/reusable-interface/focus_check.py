"""Distinguish near focus mismatch from persistent contrast loss."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from interface_model import write
from analyze import read
from reference_model import FRESH, surfaces
from screen import WL, PIVOT_Z, REAR_Z, PUPIL_Z, aimed_paths, phase_samples, score, grid, at_case, specimens
from seating_trial import fit_record

FOCUS = np.linspace(-.5, .5, 101)
NEAR_CASES = (FRESH[4], FRESH[5], FRESH[6])


def sweep(task):
    sphere, design, coefficient, view = task
    specimen = specimens(sphere)[design]
    stacks = surfaces(specimen, specimen.calibrate(), coefficient)
    source = 1000/(view[0]-PIVOT_Z+REAR_Z)
    behind = source-np.array(specimen.targets)
    curvature = behind/(1+(PUPIL_Z-REAR_Z)*behind/1000)
    samples, tilts = [], []
    for wavelength, form in zip(WL, stacks, strict=True):
        case = at_case(view, wavelength)
        xy, metric, shifts, affine, inverse = grid(97, case.pupil, wavelength)
        path, inside, _ = aimed_paths(form, case, xy, True)
        assert inside.all()
        wave = path-(xy**2 @ curvature)/2000
        fit = inverse @ wave
        centered = wave-affine @ fit
        term = np.sum(xy**2, axis=1)/2000
        samples.append(np.array([phase_samples(np.exp(1j*metric.phase*(centered+focus*term)), metric, shifts)
                                 for focus in FOCUS]))
        tilts.append(fit[1:])
    offsets = np.array(tilts)-tilts[1]
    scores = [score(row, offsets) for row in np.array(samples).transpose(1,0,2)]
    return [dict(sphere_d=sphere, design=specimen.name, distance_mm=view[0], gaze_deg=view[1],
                 azimuth_deg=view[2], pupil_mm=view[3], added_curvature_d=focus, score=value)
            for focus,value in zip(FOCUS,scores,strict=True)]


def main():
    tasks = []
    for r in read("reference_selection.csv"):
        sphere = int(r["sphere_d"])
        idx = next(i for i,s in enumerate(specimens(sphere)) if s.name == r["design"])
        coeff = np.array([float(r[k]) for k in ("a4_um","a6_um","anisotropic_um","cross_um")])/1000
        devices = [(idx,coeff), *((i,fit_record(specimens(sphere)[i])) for i in (0,2))]
        tasks.extend((sphere,i,c,view) for i,c in devices for view in NEAR_CASES)
    with ProcessPoolExecutor(max_workers=4) as pool:
        groups = list(pool.map(sweep,tasks))
    scores = read("reference_evaluation.csv")
    for series in groups:
        current = series[len(FOCUS)//2]
        original = next(r for r in scores if r["subset"] == "new"
                        and all(r[k] == str(current[k]) for k in
                                ("sphere_d","design","distance_mm","gaze_deg","azimuth_deg","pupil_mm")))
        assert abs(current["score"]-float(original["fixed"])) < 1e-10
        best = max(series,key=lambda x:x["score"])
        assert abs(best["added_curvature_d"]) < .5
        print(current["sphere_d"],current["design"],current["distance_mm"],current["gaze_deg"],
              f'fixed {current["score"]:.3f}, peak {best["score"]:.3f} at {best["added_curvature_d"]:+.2f} D')
    write("near_focus.csv.gz", [row for group in groups for row in group])


if __name__ == "__main__":
    main()
