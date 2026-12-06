"""Check fixed optical focus adjustments and alternative bending geometries."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path
import csv
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "reusable-interface"))
from interface_model import Mount, design, stack, wrapped_power, GRID
from reference_model import FRESH
from screen import WL, evaluate, vertex_power

# These tuples differ from the original fitting and comparison cases.
VIEWS = {
    "near_center": (305, 0, 0, 5),
    "near_large_pupil": (365, 0, 0, 6),
    "near_oblique": (375, 21, 55, 5),
    "distance_center": (np.inf, 0, 0, 5),
    "distance_large_pupil": (np.inf, 0, 0, 6),
    "distance_oblique": (np.inf, 25, 105, 5),
    "near_small_pupil": (300, 0, 0, 3),
    "intermediate_center": (600, 0, 0, 5),
}
# Use the existing failure as a diagnostic, and compare neighboring tuples.
OFFSETS = (-.15, -.10, -.05, 0., .05, .10, .15)
QUARTICS = (-12., -6., 0., 6., 12.)  # um of sag at r = 12 mm
BEND_VIEWS = {"matched_near": FRESH[4], "oblique": FRESH[7], "wide": FRESH[10],
              "distance_center": VIEWS["distance_center"]}


@dataclass(frozen=True)
class EqualSag:
    """Apply the entrance sag difference at the same X,Y to the exit surface."""
    exit: object
    old: object
    new: object

    @property
    def z(self):
        return self.exit.z + self.new.z - self.old.z

    @property
    def cx(self):
        return self.exit.base.cx + self.new.cx - self.old.cx

    @property
    def cy(self):
        return self.exit.base.cy + self.new.cy - self.old.cy

    @property
    def n0(self):
        return self.exit.n0

    @property
    def n1(self):
        return self.exit.n1

    def geometry(self, points):
        z, g = self.exit.geometry(points)
        d0, g0 = self.old.geometry(points)
        d1, g1 = self.new.geometry(points)
        return z + d1 - d0, g + g1 - g0


def bend_trial(task):
    sphere, architecture, offset, method, grid = task
    specimen, _ = design(sphere, architecture)
    nominal = [stack(Mount(sphere, architecture, 2, 0, 0., 0.), i) for i in range(3)]
    forms = [stack(Mount(sphere, architecture, 2, offset, 1., 1.), i) for i in range(3)]
    if method == "equal_sag":
        for form, original in zip(forms, nominal, strict=True):
            form[-1] = EqualSag(original[-1], original[-2], form[-2])
    actual = forms[1]
    old = nominal[1]
    t = actual[-1].geometry(GRID)[0] - actual[-2].geometry(GRID)[0]
    t0 = old[-1].geometry(GRID)[0] - old[-2].geometry(GRID)[0]
    change = np.max(abs(t-t0))*1000
    assert np.isfinite(t).all() and t.min() > 0
    if method == "equal_sag":
        assert change < 1e-8
        powers = [vertex_power(actual, i) for i in (0,1)]
    else:
        powers = wrapped_power(actual)
    error = np.max(abs(powers-np.asarray(specimen.targets)))
    return [dict(sphere=sphere, architecture=architecture, radius_shift_mm=offset, method=method,
                 grid=grid, max_thickness_change_um=change, max_power_error_d=error,
                 view=label, **evaluate(forms,specimen.targets,view,grid)) for label,view in BEND_VIEWS.items()]


def focus_trial(task):
    sphere, architecture, power, quartic, grid = task
    specimen, _ = design(sphere, architecture)
    forms = [stack(Mount(sphere, architecture, 2, 0, 0., 0.), i) for i in range(3)]
    change = power/(1000*(forms[1][-1].n1-forms[1][-1].n0))
    for form in forms:
        exit = form[-1]
        last = exit.base
        form[-1] = replace(exit, base=replace(last, cx=last.cx+change, cy=last.cy+change,
                                              a4=last.a4+quartic/1000))
    assert np.allclose(wrapped_power(forms[1])-specimen.targets,power,rtol=0,atol=1e-10)
    exit = forms[1][-1].geometry(GRID)[0]
    entrance = forms[1][-2].geometry(GRID)[0]
    assert np.isfinite(exit).all() and (exit-entrance).min() > .8
    return [dict(sphere=sphere, architecture=architecture, power_offset_d=power,
                 a4_change_um=quartic, grid=grid, view=label, **evaluate(forms,specimen.targets,view,grid))
            for label,view in VIEWS.items()]


def write(name, rows):
    with (ROOT/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for row in rows for k in row)),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    focus_methods = sorted(set(product(OFFSETS,(0.,))) | set(product((0.,),QUARTICS)))
    focus_jobs = [(s,a,p,q,65) for s,a,(p,q) in product((-5,-9),(0,2),focus_methods)]
    focus_jobs += [(s,a,p,q,129) for s,a,(p,q) in product((-5,-9),(0,2),
                                            ((0.,0.),(.1,0.),(-.1,0.),(0.,6.),(0.,-6.)))]
    bend_jobs = list(product((-5,-9), (0,2), (-2,0,2), ("equal_sag","equal_curvature"), (97,129)))
    with ProcessPoolExecutor(max_workers=5) as pool:
        focus = pool.map(focus_trial, focus_jobs)
        bend = pool.map(bend_trial, bend_jobs)
        write("focus.csv",[row for group in focus for row in group])
        write("bend.csv",[row for group in bend for row in group])


if __name__=="__main__":
    main()
