"""Follow-up on new gaze/distance pairs, with the overlay parameters frozen."""
from dataclasses import replace
from itertools import product
import csv
import numpy as np
from diagnose import (ROOT, TARGET, CASE, BUILD, Mount, LEGACY_DIRS, FRAC, FOCUS,
                      PupilMTF, aim, calibrate, fit_wavefront, lenses, opd, pupil_grid,
                      stack, write_csv)

def main():
    with (ROOT/"legacy"/"mounting_surface_coefficients.csv").open() as f:
        entry = next(r for r in csv.DictReader(f)
                     if r["rx"]=="minus2_cyl_minus1" and r["profile"]=="V4 freeform")
    coeff = np.array([float(entry[key])/1000 for key in
                      ("a4_um","a6_um","xy4_aniso_um","xy4_cross_um")])
    extra = calibrate(BUILD, TARGET)
    n = 129
    xy, mask = pupil_grid(n, CASE.pupil)
    metric = PupilMTF(xy, mask, CASE.wavelength)
    rows = []
    for distance, gaze in product((250.,600.), (10.,24.)):
        case = replace(CASE, distance=distance, field=gaze)
        overlay = stack(extra, coeff, case, Mount())
        phase, footprint = opd(overlay, case, xy)
        assert np.all(np.linalg.norm(footprint,axis=1) <= BUILD.diameter/2)
        group = []
        for label, lens in lenses(overlay).items():
            comparator, _ = aim(lens, case, coordinates=xy, path=True)
            fixed, higher, values, _ = fit_wavefront(xy, phase-comparator)
            shifts = FRAC*(n-1)*LEGACY_DIRS
            sweep = metric.samples(fixed, shifts, FOCUS).min(axis=1)
            pick = np.argmax(sweep)
            assert 0 < pick < len(FOCUS)-1
            group.append(dict(pivot_distance_mm=distance, gaze_deg=gaze, reference=label,
                              fixed=sweep[len(FOCUS)//2], best_common=sweep[pick],
                              compensation_d=FOCUS[pick], directional_gap_d=np.ptp(values),
                              higher_rms_um=1000*np.std(higher)))
        sign_reversal = min(r["compensation_d"] for r in group) <= -.01 and max(
            r["compensation_d"] for r in group) >= .01
        spread = np.ptp([r["fixed"] for r in group])
        print(f"{distance:g} mm, {gaze:g}°: fixed MTF spread {spread:.4f}, "
              f"compensation {[float(r['compensation_d']) for r in group]}, reversal {sign_reversal}")
        rows.extend(group)
    write_csv("repeat_check.csv", rows)

if __name__ == "__main__":
    main()
