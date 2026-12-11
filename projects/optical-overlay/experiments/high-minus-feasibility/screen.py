"""Trace stronger prescriptions on the existing rotating-pupil bench."""
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "constrained-surface-design"))
from redesign import DIRECTIONS, FREQUENCIES, WL, WEIGHTS, at_case, grid, shape, spectral
from robust import read_designs
from design import Surface, PIVOT_Z, PUPIL_LEVER, eye, index, trace, vertex_power
from tolerance import Mount

PICTURE = (FREQUENCIES[:, None, None] * DIRECTIONS[None]).reshape(8, 2) * 180 / np.pi
REAR_Z = 3.07
PUPIL_Z = PIVOT_Z - PUPIL_LEVER
DIAMETER = 38
SPHERES = (-2, -5, -9)
CYLINDER = -1
VIEWS = ((np.inf, 0, 0, 5), (400, 0, 0, 5), (400, 17, 45, 5),
         (400, 25, 0, 5), (400, 25, 45, 5), (400, 25, 90, 5),
         (400, 30, 0, 5), (400, 30, 45, 5), (400, 30, 90, 5),
         (np.inf, 30, 45, 5), (350, 32, 60, 6), (400, 35, 90, 6))

@dataclass(frozen=True)
class Specimen:
    name: str
    targets: tuple
    carrier_power: float | None
    front_radius: float
    nd: float
    abbe: float

    def front(self, wavelength):
        lens_index = index(self.nd, self.abbe, wavelength)
        c = 1 / self.front_radius
        if self.carrier_power is None:
            return [Surface(REAR_Z - 1.05, c, c, 1, lens_index)]
        carrier = index(1.586, 30, wavelength)
        layer = index(1.46, 50, wavelength)
        front = Surface(0, c, c, 1, carrier)
        front_green = replace(front, n1=1.586)
        def power(back):
            return vertex_power([front_green, Surface(2, back, back, 1.586, 1)], 0)
        back = brentq(lambda k: power(k) - self.carrier_power, -.03, .04)
        return [front, Surface(2, back, back, carrier, layer),
                Surface(2.02, back, back, layer, lens_index)]

    def stack(self, wavelength, curves):
        surfaces = self.front(wavelength)
        return surfaces + [Surface(REAR_Z, *curves, surfaces[-1].n1, 1)]

    def calibrate(self):
        return tuple(brentq(lambda k: vertex_power(self.stack(WL[1], (k, k)), i) - target,
                            -.04, .045, xtol=1e-14)
                     for i, target in enumerate(self.targets))


def geometry(surfaces):
    theta = np.arange(720) * (2 * np.pi / 720)
    points = (np.linspace(0, DIAMETER / 2, 39)[:, None, None]
              * np.column_stack((np.cos(theta), np.sin(theta)))).reshape(-1, 2)
    heights = [s.geometry(points)[0] for s in surfaces]
    lens = heights[-1] - heights[-2]
    return dict(minimum_mm=lens.min(), edge_min_mm=lens[-len(theta):].min(),
                edge_max_mm=lens[-len(theta):].max(), center_mm=lens[0],
                min_spacing_mm=np.diff(heights, axis=0).min(),
                stack_edge_max_mm=(heights[-1]-heights[0])[-len(theta):].max())


def phase_samples(field, metric, shifts):
    samples = []
    for x, y in shifts:
        dx, dy = int(np.floor(x)), int(np.floor(y))
        u, v = x - dx, y - dy
        value = 0j
        for i, j, weight in ((0, 0, (1-u)*(1-v)), (1, 0, u*(1-v)),
                             (0, 1, (1-u)*v), (1, 1, u*v)):
            if weight:
                left, right = metric.pairs(dx+i, dy+j)
                value += weight * np.vdot(field[left], field[right]) / len(field)
        samples.append(value)
    return np.array(samples)


def score(lines, tilts):
    return abs(WEIGHTS @ (lines * np.exp(2j*np.pi*(tilts @ PICTURE.T)))).reshape(2, 4).min(axis=1).mean()


def aimed_paths(surfaces, case, xy, check_both, diameter=DIAMETER, aperture_center=(0., 0.)):
    """Extend the original fixed-point aim and check the actual traced pupil residual."""
    gaze, _, _, target, source = eye(case, 1, xy)
    return aim_to_plane(surfaces, gaze, target, source, check_both, diameter, aperture_center)


def aim_to_plane(surfaces, gaze, target, source, check_both, diameter, aperture_center):
    """Trace to an explicitly supplied pupil plane in the stack's coordinate frame."""
    start_z = -8.
    position = target[:, :2] - (target[:, 2]-start_z)[:, None]*gaze[:2]/gaze[2]
    for step in range(64):
        starts = np.column_stack((position, np.full(len(target), start_z)))
        if source is None:
            directions = np.repeat(gaze[None], len(target), axis=0)
        else:
            directions = starts-source
            directions /= np.linalg.norm(directions, axis=1)[:, None]
        final, out = trace(surfaces, starts, directions)
        after = ((target-final) @ gaze)/(out @ gaze)
        residual = final + after[:, None]*out - target
        if np.max(np.abs(residual)) < 2e-7:
            _, _, path = trace(surfaces, starts, directions, optical_path=True)
            before = starts @ gaze if source is None else np.linalg.norm(starts-source, axis=1)
            entrance, _ = trace(surfaces[:-1], starts, directions)
            inside = np.linalg.norm(entrance[:, :2]-aperture_center, axis=1) <= diameter/2
            if check_both:
                inside &= np.linalg.norm(final[:, :2]-aperture_center, axis=1) <= diameter/2
            return before + path + after, inside, step+1
        position -= residual[:, :2] - residual[:, 2, None]*gaze[:2]/gaze[2]
    raise ValueError("Ray aiming did not converge within 64 iterations.")



def evaluate(stacks, targets, condition, n, check_both=True, diameter=DIAMETER,
             aperture_center=(0., 0.), ray_aim=aimed_paths):
    distance = condition[0]
    source = 0 if np.isinf(distance) else 1000/(distance-PIVOT_Z+REAR_Z)
    behind = source - np.array(targets)
    curvature = behind / (1 + (PUPIL_Z-REAR_Z)*behind/1000)
    wavelengths = []
    results = []
    tilts = []
    coverage = []
    iterations = []
    for wl, surfaces in zip(WL, stacks, strict=True):
        case = at_case(condition, wl)
        xy, metric, shifts, affine, inverse = grid(n, case.pupil, wl)
        with np.errstate(invalid="ignore", divide="ignore"):
            try:
                path, inside, steps = ray_aim(surfaces, case, xy, check_both, diameter, aperture_center)
            except ValueError as error:
                return dict(status="trace_failure", diagnostic=str(error))
        iterations.append(steps)
        coverage.append(inside.mean())
        if not inside.all():
            continue
        residual = path - (xy**2 @ curvature)/2000
        fit = inverse @ residual
        centered = residual - affine @ fit
        quadratic = np.column_stack((affine, xy[:, 0]**2 / 2000,
                                      xy[:, 0]*xy[:, 1] / 1000, xy[:, 1]**2 / 2000))
        coefficients = np.linalg.lstsq(quadratic, residual, rcond=None)[0]
        mean = (coefficients[3] + coefficients[5])/2
        hessian = np.array([[coefficients[3], coefficients[4]], [coefficients[4], coefficients[5]]])
        wavelengths.append((mean, np.ptp(np.linalg.eigvalsh(hessian))))
        corrections = (centered, centered - mean*np.sum(xy**2, axis=1)/2000, residual - quadratic@coefficients)
        results.append([phase_samples(np.exp(1j*metric.phase*w), metric, shifts) for w in corrections])
        tilts.append(fit[1:])
    if min(coverage) < 1:
        return dict(status="clipped", coverage=min(coverage), max_aim_iterations=max(iterations))
    tilts = np.array(tilts)
    angles = tilts - tilts[1]
    fixed, focused, quadratic = np.array(results).transpose(1, 0, 2)
    return dict(status="ok", coverage=1.0, max_aim_iterations=max(iterations), fixed=score(fixed, angles),
                mean_centered=score(focused, angles), quadratic_centered=score(quadratic, angles),
                color_aligned=score(fixed, np.zeros_like(angles)),
                all_diagnostics=score(quadratic, np.zeros_like(angles)),
                green_mean_d=wavelengths[1][0], green_astig_d=wavelengths[1][1],
                lateral_color_arcmin=np.linalg.norm(tilts[0]-tilts[2])*180/np.pi*60)


def write(name, rows):
    with (ROOT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def specimens(sphere):
    target = (sphere, sphere+CYLINDER)
    return [
        Specimen("Full correction patch", target, 0, 80, 1.49, 57),
        Specimen("High-index patch", target, 0, 80, 1.67, 32),
        Specimen("Powered carrier + patch", target, sphere+2, 80, 1.49, 57),
        *[Specimen(f"Modeled meniscus +{base} D front", target, None, 670/base, 1.67, 32)
          for base in (2, 4, 6)],
    ]


def main():
    baseline, _ = read_designs()
    condition = VIEWS[2]
    old = spectral(baseline, condition, 65, Mount())
    replay = evaluate([shape(baseline, at_case(condition, wl)) for wl in WL],
                      (-2, -3), condition, 65, check_both=False)
    assert abs(old["broadband"] - replay["fixed"]) < 1e-12, (old, replay)
    all_designs = [specimen for sphere in SPHERES for specimen in specimens(sphere)]
    write("geometry.csv", [describe(specimen) for specimen in all_designs])
    with ProcessPoolExecutor(max_workers=4) as pool:
        optical = list(pool.map(trace_views, all_designs))
    write("optical.csv", [row for rows in optical for row in rows])


def describe(specimen):
    curves = specimen.calibrate()
    stack = specimen.stack(WL[1], curves)
    powers = [vertex_power(stack, axis) for axis in (0, 1)]
    assert np.allclose(powers, specimen.targets, rtol=0, atol=1e-8)
    g = geometry(stack)
    assert g["min_spacing_mm"] > 0
    front, last = stack[-2:]
    # Prescribe a one-percent loss of curvature departure from the patch entrance.
    perturbed = replace(last, cx=front.cx+.99*(last.cx-front.cx),
                        cy=front.cy+.99*(last.cy-front.cy))
    shift = [vertex_power(stack[:-1]+[perturbed], i)-power for i,power in enumerate(powers)]
    return dict(sphere_d=specimen.targets[0], cylinder_d=CYLINDER, design=specimen.name,
                surface_index=specimen.nd, surface_abbe=specimen.abbe,
                carrier_power_d=specimen.carrier_power, computed_vertex_x_d=powers[0],
                computed_vertex_y_d=powers[1], **g,
                shift_x_d_at_1pct_curvature_departure_loss=shift[0],
                shift_y_d_at_1pct_curvature_departure_loss=shift[1])


def trace_views(specimen):
    curves = specimen.calibrate()
    stacks = [specimen.stack(wl, curves) for wl in WL]
    views = list(product((97,), VIEWS)) + list(product((129,), (VIEWS[2], VIEWS[7])))
    rows = []
    for n, condition in views:
        distance, angle, azimuth, pupil = condition
        result = evaluate(stacks, specimen.targets, condition, n)
        rows.append(dict(sphere_d=specimen.targets[0], cylinder_d=CYLINDER,
                         design=specimen.name, grid=n, distance_mm=distance,
                         gaze_deg=angle, azimuth_deg=azimuth, pupil_mm=pupil, **result))
    print(specimen.targets[0], specimen.name, flush=True)
    return rows


if __name__ == "__main__":
    main()
