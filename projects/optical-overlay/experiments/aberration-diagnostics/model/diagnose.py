"""No-print diagnostics for the frozen V5 overlay. Distances mm, power D."""
import csv
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import brentq
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "legacy"))
from budget import CASES
from design import Surface, aim, calibrate, eye, reference, vertex_power
from tolerance import BUILD, TARGETS, Mount, compute, opd, stack

TARGET = TARGETS["minus2_cyl_minus1"]
CASE = CASES[0]
FOCUS = np.arange(-60, 61) / 100
FRAC = .33
CUTOFF = (CASE.pupil / (CASE.wavelength * 1e-6)) * np.pi / 180
ANGLES = np.arange(4)*np.pi/4
LEGACY_DIRS = np.column_stack((np.cos(ANGLES), np.sin(ANGLES)))


def pupil_grid(n, diameter):
    q = np.linspace(-diameter/2, diameter/2, n)
    x, y = np.meshgrid(q, q)
    mask = x*x + y*y <= (diameter/2)**2 + 1e-11
    return np.column_stack((x[mask], y[mask])), mask


def fit_wavefront(xy, wave):
    x, y = xy.T
    design = np.column_stack((np.ones(len(x)), x, y, x*x/2000, x*y/1000, y*y/2000))
    linear = design[:, :3] @ np.linalg.lstsq(design[:, :3], wave, rcond=None)[0]
    coefs = np.linalg.lstsq(design, wave, rcond=None)[0]
    fixed = wave - linear
    full_residual = wave - design @ coefs
    curvature = np.array([[coefs[3], coefs[4]], [coefs[4], coefs[5]]])
    values, axes = np.linalg.eigh(curvature)
    return fixed, full_residual, values, axes


class PupilMTF:
    """Aperiodic autocorrelation, with V5's interpolation of its magnitude."""
    def __init__(self, xy, mask, wavelength):
        self.mask = mask
        self.n = mask.shape[0]
        self.phase = 2*np.pi/(wavelength*1e-6)
        self.radius_sq = np.sum(xy*xy, axis=1)
        self.count = len(xy)

    @lru_cache(maxsize=None)
    def pairs(self, dx, dy):
        def interval(shift):
            return slice(max(0, -shift), self.n-max(0, shift))
        a = interval(dy), interval(dx)
        b = interval(-dy), interval(-dx)
        overlap = self.mask[a] & self.mask[b]
        indices = np.zeros_like(self.mask, dtype=int)
        indices[self.mask] = np.arange(self.count)
        return indices[a][overlap], indices[b][overlap]

    def samples(self, wave, shifts, focus=(0.,)):
        focus = np.asarray(focus)
        wave = self.phase*(wave[None, :] + focus[:, None]*self.radius_sq/2000)
        field = np.exp(1j*wave)
        integer = {}
        samples = []
        for x, y in shifts:
            dx, dy = int(np.floor(x)), int(np.floor(y))
            u, v = x-dx, y-dy
            out = np.zeros(len(focus))
            for ox, oy, weight in ((0,0,(1-u)*(1-v)), (1,0,u*(1-v)), (0,1,(1-u)*v), (1,1,u*v)):
                if not weight:
                    continue
                key = dx+ox, dy+oy
                if key not in integer:
                    a, b = self.pairs(*key)
                    integer[key] = abs(np.sum(field[:, a] * field[:, b].conj(), axis=1))/self.count
                out += weight*integer[key]
            samples.append(out)
        return np.column_stack(samples)

    def spectrum(self, wave, directions, focus, fractions):
        n_fft = 2**int(np.ceil(np.log2(2*self.n-1)))
        field = np.zeros_like(self.mask, dtype=complex)
        field[self.mask] = np.exp(1j*self.phase*(wave+focus*self.radius_sq/2000))
        otf = abs(np.fft.ifft2(abs(np.fft.fft2(field, s=(n_fft,n_fft)))**2))/self.count
        shifts = (fractions[:, None, None]*directions[None, :, :]*(self.n-1)).reshape(-1, 2)
        return map_coordinates(otf, shifts[:, ::-1].T, order=1, mode="grid-wrap",
                               prefilter=False).reshape(len(fractions), -1)


def lenses(overlay):
    legacy = reference(TARGET, CASE.wavelength)
    rear_z = overlay[-1].z
    matched = [replace(s, z=s.z+rear_z-legacy[-1].z) for s in legacy]
    front = Surface(0, 1/110, 1/110, 1, 1.60)

    def power(c, i):
        return vertex_power([front, Surface(rear_z, c, c, 1.60, 1)], i)
    rear = Surface(rear_z, *(brentq(lambda c: power(c,i)-d, 0, .04)
                            for i, d in enumerate(TARGET)), 1.60, 1)
    return {"legacy": legacy, "matched_rear": matched, "distinct_meniscus": [front, rear]}


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def controls():
    xy, mask = pupil_grid(129, CASE.pupil)
    _, _, _, pupils, source = eye(CASE, 1, xy)
    air = [Surface(0,0,0,1,1)]
    wave, _ = aim(air, CASE, coordinates=xy, path=True)
    error = np.max(abs(wave-np.linalg.norm(pupils-source,axis=1)))
    assert error < 1e-6
    a = np.deg2rad(27)
    rot = np.array([[np.cos(a),-np.sin(a)], [np.sin(a),np.cos(a)]])
    base = .117 + xy @ np.array([.0004, -.0002])
    w_toric = base + np.sum((xy @ rot)**2 * [-.1,.3], axis=1)/2000
    for w, theory in ((base+.20*np.sum(xy*xy,axis=1)/2000, [.2,.2]),
                      (w_toric, [-.1,.3])):
        _, higher, values, _ = fit_wavefront(xy,w)
        assert np.max(abs(values-theory)) < 1e-8 and np.max(abs(higher)) < 1e-12
    metric = PupilMTF(xy, mask, CASE.wavelength)
    zero = np.zeros(len(xy))
    ideal = 2/np.pi*(np.arccos(FRAC)-FRAC*np.sqrt(1-FRAC**2))
    scores = metric.samples(zero, FRAC*128*LEGACY_DIRS)[0]
    assert np.max(abs(scores-ideal)) < .005
    fft = metric.spectrum(w_toric-base, LEGACY_DIRS, 0, np.array([FRAC]))[0]
    direct = metric.samples(w_toric-base, FRAC*128*LEGACY_DIRS)[0]
    fft_error = max(abs(fft-direct))
    assert fft_error < 1e-12
    assert np.argmax(np.min(metric.samples(.20*metric.radius_sq/2000,
                                           FRAC*128*LEGACY_DIRS, FOCUS), axis=1)) == 40
    print(f"Controls: air error {error:.3g} mm, ideal analytic {ideal:.6f}, "
          f"grid {scores.min():.6f}–{scores.max():.6f}, FFT vs direct {fft_error:.3g}")


def compare_v5():
    csv_path = ROOT / "legacy"
    def rows(name):
        with (csv_path / name).open() as f:
            return list(csv.DictReader(f))
    old, new = rows("expected_seating_budget.csv"), rows("seating_budget.csv")
    assert len(old) == len(new) == 768
    worst = 0.
    for a, b in zip(old, new):
        assert a.keys() == b.keys()
        for key in a:
            if a[key] == b[key]:
                continue
            difference = abs(float(a[key])-float(b[key]))
            assert difference < 1e-8, (key, a[key], b[key])
            worst = max(worst, difference)
    print(f"V5 reproduction: {len(old)} rows, max numeric difference {worst:.3g}")


def main():
    compare_v5()
    controls()
    coeff = next(row for row in csv.DictReader((ROOT/"legacy"/"mounting_surface_coefficients.csv").open())
                 if row["rx"] == "minus2_cyl_minus1" and row["profile"] == "V4 freeform")
    keys = ["a4_um","a6_um","xy4_aniso_um","xy4_cross_um"]
    coeff = np.array([float(coeff[k])/1000 for k in keys])
    extra = calibrate(BUILD, TARGET)
    nominal = stack(extra, coeff, CASE, Mount())
    refs = lenses(nominal)
    for name, lens in {**refs, "overlay": nominal}.items():
        # V5 vertex_power reads the central curvatures on unwrapped surfaces.
        if name == "overlay":
            lens = [*lens[:-1], lens[-1].surface.base]
        powers = [vertex_power(lens, i) for i in range(2)]
        assert max(abs(np.array(powers)-TARGET)) < 1e-7
        print(name, "rear z mm", lens[-1].z, "back vertex powers D", powers)
    cases = {"near_oblique": CASE, "near_axial": replace(CASE,field=0),
             "far_oblique": replace(CASE,distance=np.inf),
             "far_axial": replace(CASE,field=0,distance=np.inf)}
    summaries, sweeps, spectra = [], [], []
    for n in (65,97,129):
        xy, mask = pupil_grid(n, CASE.pupil)
        metric = PupilMTF(xy, mask, CASE.wavelength)
        for name, case in cases.items():
            surfaces = stack(extra, coeff, case, Mount())
            wave, footprint = opd(surfaces, case, xy)
            assert np.all(np.linalg.norm(footprint,axis=1) <= BUILD.diameter/2)
            for label, lens in refs.items():
                ref, _ = aim(lens, case, coordinates=xy, path=True)
                fixed, higher, values, axes = fit_wavefront(xy, wave-ref)
                dirs = np.vstack((LEGACY_DIRS, axes.T))
                shifts = FRAC*(n-1)*dirs
                points = metric.samples(fixed, shifts, FOCUS)
                zero = len(FOCUS)//2
                legacy = points[:,:4].min(axis=1)
                pick = np.argmax(legacy)
                assert 0 < pick < len(FOCUS)-1
                residual_tilt = np.linalg.lstsq(np.column_stack((np.ones(len(xy)),xy)),
                                                wave-ref,rcond=None)[0][1:]
                full_comp = metric.samples(higher, shifts)[0,:4].min()
                sea = dict(grid=n, case=name, reference=label,
                           fixed=legacy[zero], best_common=legacy[pick], common_d=FOCUS[pick],
                           two_quadratics_removed=full_comp, low_curvature_d=values[0],
                           high_curvature_d=values[1], mean_d=values.mean(),
                           cylinder_gap_d=np.ptp(values),
                           higher_rms_um=1000*np.std(higher), fixed_rms_um=1000*np.std(fixed),
                           peak_eig1_d=FOCUS[np.argmax(points[:,4])],
                           peak_eig2_d=FOCUS[np.argmax(points[:,5])],
                           relative_tilt_x_mrad=1000*residual_tilt[0],
                           relative_tilt_y_mrad=1000*residual_tilt[1])
                summaries.append(sea)
                if n == 65 and label == "legacy":
                    original = compute(ref,wave,xy,mask,case.wavelength,1.)
                    assert abs(original["mtf_phase_fixed"]-legacy[zero]) < 1e-10
                if n == 129:
                    fields = ["min_legacy", "eig1", "eig2"]
                    for f, data in zip(FOCUS,np.column_stack((legacy,points[:,4:]))):
                        sweeps.append(dict(case=name,reference=label,compensation_d=f,
                                           **dict(zip(fields,data))))
                    fractions = np.linspace(0,.80,81)
                    for phase, correction, state in ((fixed,0,"fixed"), (fixed,FOCUS[pick],"best_common"),
                                                      (higher,0,"both_quadratics_removed")):
                        curves = metric.spectrum(phase, dirs, correction, fractions)
                        for frac, data in zip(fractions,np.column_stack((curves[:,:4].min(axis=1),curves[:,4:]))):
                            spectra.append(dict(case=name,reference=label,state=state,
                                                cycles_per_degree=frac*CUTOFF,**dict(zip(fields,data))))
    write_csv("summary.csv", summaries)
    write_csv("through_focus.csv", sweeps)
    write_csv("mtf_frequency.csv", spectra)
    for label in refs:
        a,b = [r for r in summaries if r["case"]=="near_oblique" and
               r["reference"]==label and r["grid"] in (97,129)]
        for key in ("fixed","best_common","two_quadratics_removed"):
            assert abs(a[key]-b[key]) < .005, (label,key,a[key],b[key])
        for key in ("common_d","low_curvature_d","high_curvature_d"):
            assert abs(a[key]-b[key]) < .02001, (label,key,a[key],b[key])
    print("Grid stability gate met across the three comparators for the principal condition.")


if __name__ == "__main__":
    main()
