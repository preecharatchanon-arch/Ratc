"""Prescribed compliance and optical coupling sensitivity on a curved carrier."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
from pathlib import Path
import argparse
import gzip
import io
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "high-minus-feasibility"))
from screen import CYLINDER, DIAMETER, WL, evaluate, index, specimens, vertex_power
from seating_trial import STRESS_VIEWS, fit_record
from freeform_trial import formatted_stack

MATERIALS = ((1.333, 55), (1.410, 50), (1.460, 50), (1.490, 57), (1.586, 30))
RESPONSES = ((0., 0.), (.5, 0.), (1., 0.), (1., .25), (1., 1.))
APERTURE = np.column_stack((np.linspace(0, DIAMETER/2, 129), np.zeros(129)))
ANGLES = np.linspace(0, 2*np.pi, 144, endpoint=False)
GRID = (APERTURE[:, 0, None, None] *
        np.column_stack((np.cos(ANGLES), np.sin(ANGLES)))[None]).reshape(-1, 2)
GAP = .020


@dataclass(frozen=True)
class Mount:
    sphere: int
    architecture: int
    material: int
    radius_shift: int
    entrance_follow: float
    exit_follow: float


@lru_cache(maxsize=None)
def design(sphere, architecture):
    specimen = specimens(sphere)[architecture]
    coefficients = fit_record(specimen)
    curves = specimen.calibrate()
    return specimen, tuple(formatted_stack(specimen, curves, wavelength, coefficients)
                           for wavelength in WL)


def wrapped_power(stack):
    return np.array([vertex_power([*stack[:-1], stack[-1].base], i) for i in (0, 1)])


def raw_stack(config, wavelength_index):
    specimen, old = design(config.sphere, config.architecture)
    wavelength = WL[wavelength_index]
    coating = index(*MATERIALS[config.material], wavelength)
    _, rear0, patch0, exit0 = old[wavelength_index]
    carrier = replace(specimen, front_radius=specimen.front_radius+config.radius_shift)
    front, rear = carrier.front(wavelength)[:2]
    delta = rear.cx-rear0.cx
    reshape = config.entrance_follow*delta
    patch = replace(patch0, cx=patch0.cx+reshape, cy=patch0.cy+reshape, n0=coating)
    rear = replace(rear, n1=coating)
    gap = patch.geometry(APERTURE)[0]-rear.geometry(APERTURE)[0]
    lift = max(0., GAP-gap.min())
    patch = replace(patch, z=patch.z+lift)
    corrected = config.exit_follow*delta
    last = replace(exit0.base, z=exit0.z+lift, cx=exit0.base.cx+corrected, cy=exit0.base.cy+corrected)
    return [front, rear, patch, replace(exit0, base=last)]


@lru_cache(maxsize=None)
def calibration(sphere, architecture, material):
    specimen, _ = design(sphere, architecture)
    nominal = raw_stack(Mount(sphere, architecture, material, 0, 0., 0.), 1)
    last = nominal[-1].base
    return (np.asarray(specimen.targets)-wrapped_power(nominal))/(1000*(last.n1-last.n0))


def stack(config, wavelength_index):
    surfaces = raw_stack(config, wavelength_index)
    dx, dy = calibration(config.sphere, config.architecture, config.material)
    last = surfaces[-1]
    surfaces[-1] = replace(last, base=replace(last.base, cx=last.base.cx+dx, cy=last.base.cy+dy))
    return surfaces


def row(config, n):
    specimen, _ = design(config.sphere, config.architecture)
    stacks = [stack(config, i) for i in range(len(WL))]
    green = stacks[1]
    _, rear, patch, last = green
    y = [surface.geometry(GRID)[0] for surface in green]
    coupling = y[2]-y[1]
    thickness = y[3]-y[2]
    assert np.isfinite(y).all() and min(coupling) > 0 and min(thickness) > 0
    nominal = replace(config, radius_shift=0)
    base = stack(nominal, 1)
    thickness_change = thickness - (base[-1].geometry(GRID)[0]-base[-2].geometry(GRID)[0])
    power = wrapped_power(green)
    if not config.radius_shift:
        assert np.allclose(power, specimen.targets, rtol=0, atol=1e-9)
    details = dict(sphere_d=config.sphere, cylinder_d=CYLINDER, design=specimen.name,
                   coupling_nd=MATERIALS[config.material][0], coupling_vd=MATERIALS[config.material][1],
                   radius_shift_mm=config.radius_shift, entrance_follow=config.entrance_follow,
                   exit_follow=config.exit_follow, grid=n, vertex_x_d=power[0], vertex_y_d=power[1],
                   power_error_d=max(abs(power-np.asarray(specimen.targets))),
                   min_layer_um=min(coupling)*1000, max_layer_um=max(coupling)*1000,
                   max_thickness_change_um=max(abs(thickness_change))*1000)
    return [dict(details, view=i, distance_mm=v[0], gaze_deg=v[1], azimuth_deg=v[2], pupil_mm=v[3],
                 **evaluate(stacks, specimen.targets, v, n)) for i,v in enumerate(STRESS_VIEWS)]


def run(config):
    mount, n = config
    return row(mount, n)


def write(name, rows):
    import csv

    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payload = output.getvalue().encode("utf-8")
    if name.endswith(".gz"):
        payload = gzip.compress(payload, mtime=0)
    (ROOT/name).write_bytes(payload)


def main():
    families = tuple(product((-5, -9), (0, 2), range(len(MATERIALS))))
    conditions = [(Mount(*g, 0, 0., 0.), 65) for g in families]
    conditions += [(Mount(*g, r, *mode), 65) for g in families for r in (-2,2) for mode in RESPONSES]
    followed = ((0, (1., 0.)), (1, (1., 0.)), (2, (0., 0.)), (2, (1., 0.)),
                (2, (1., .85)), (2, (1., .90)), (2, (1., .95)), (2, (1., 1.)),
                (3, (1., 0.)), (4, (0., 0.)), (4, (1., 1.)))
    # Repeat the original control and the transition where close co-bending begins to pass.
    selected = [x for x in followed if x[0] == 2 or x[1] == (1., 1.)]
    groups_fine = [*product((-5,-9), (0,2), (-2,2), (97,), followed),
                   *product((-5,-9), (0,2), (-2,2), (129,), selected)]
    bases_fine = sorted({(p,a,k,n) for p,a,_,n,(k,_) in groups_fine})
    fine = [(Mount(p,a,k,0,0.,0.), n) for p,a,k,n in bases_fine]
    fine += [(Mount(p,a,k,r,*mode), n) for p,a,r,n,(k,mode) in groups_fine]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fine-only", action="store_true", help="keep the completed 65-point sweep")
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=5) as pool:
        if not args.fine_only:
            groups = list(pool.map(run, conditions, chunksize=2))
            write("interface_sweep.csv.gz", [r for group in groups for r in group])
        groups = list(pool.map(run, fine, chunksize=2))
        write("fine_checks.csv.gz", [r for group in groups for r in group])



if __name__ == "__main__":
    main()
