"""Trace smooth localized exit-surface figure errors on the frozen prototype."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import product

import numpy as np

from optimize import APERTURE, POWER, evaluate, vertex_power, write
from validation import frozen, read_local

# Radius of the compact support, not a footprint diameter or an RMS statistic.
WIDTHS = (2., 4.)
HEIGHTS = (-5., -2., -1., -.5, .5, 1., 2., 5.)
SMALL_HEIGHTS = (-.3, -.2, -.1, .1, .2, .3)
CENTERS = (5., 9., 13.)
VIEWS = (
    ("axial", (np.inf, 0., 0., 5.)),
    ("far_right", (np.inf, 25., 0., 5.)),
    ("far_left", (np.inf, 25., 180., 5.)),
    ("near_right", (400., 25., 0., 5.)),
)


@dataclass(frozen=True)
class LocalFigure:
    nominal: object
    center_mm: float
    radius_mm: float
    height_um: float

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, "nominal"), name)

    def geometry(self, points):
        z, gradient = self.nominal.geometry(points)
        delta = points - [self.center_mm, 0.]
        scale = np.maximum(0., 1. - np.sum(delta**2, axis=1)/self.radius_mm**2)
        amplitude = self.height_um/1000.
        return z + amplitude*scale**4, (
            gradient - (8.*amplitude*scale**3/self.radius_mm**2)[:, None]*delta
        )


def trace_job(job):
    center, width, height, n = job
    originals = frozen(read_local("selected.csv")[0])
    updated = [[*stack[:-1], LocalFigure(stack[-1], center, width, height)] for stack in originals]
    expected = np.array([vertex_power(originals[1], i) for i in (0, 1)])
    # Zero added sag and slope in a neighborhood of the vertex.
    assert center > width
    np.testing.assert_array_equal([vertex_power(updated[1], i) for i in (0, 1)], expected)
    points = np.array([[center, 0.], [center + width/3., width/4.], [center+width+.1, 0.]])
    exit_surface = updated[1][-1]
    sag, grad = exit_surface.geometry(points)
    assert np.isclose(sag[0] - exit_surface.nominal.geometry(points)[0][0], height/1000., atol=1e-14)
    step = 1e-4
    numeric = np.column_stack([(exit_surface.geometry(points+h)[0] - exit_surface.geometry(points-h)[0])/(2*step)
                               for h in np.eye(2)*step])
    assert np.max(np.abs(numeric - grad)) < 1e-8
    return [dict(center_mm=center, support_radius_mm=width, peak_sag_um=height, grid=n,
                 view=name, **evaluate(updated, (POWER, POWER), view, n, diameter=APERTURE))
            for name, view in VIEWS]


def main():
    # Include one zero-height control at each grid. All nonzero configurations
    # are screened at 97 points and the design-relevant affected zone is replayed.
    jobs = [(5., 2., 0., n) for n in (97, 129)]
    jobs += [(x,r,h,97) for x,r,h in product(CENTERS,WIDTHS,HEIGHTS)]
    jobs += [(x,r,h,n) for x,r,h,n in product((13.,),WIDTHS,SMALL_HEIGHTS,(97,129))]
    jobs += [(x,r,h,129) for x,r,h in product(CENTERS,WIDTHS,(-2.,-1.,-.5,.5,1.,2.))]
    with ProcessPoolExecutor(max_workers=6) as pool:
        result = [r for group in pool.map(trace_job, jobs) for r in group]
    nominal = {(r["grid"], r["view"]): r["fixed"] for r in result if r["peak_sag_um"] == 0.}
    assert len(nominal) == 8 and all(r["status"] == "ok" for r in result)
    for row in result:
        row["paired_loss"] = nominal[row["grid"], row["view"]] - row["fixed"]
    key = lambda r: (r["center_mm"], r["support_radius_mm"], r["peak_sag_um"], r["view"])
    low = {key(r): r["paired_loss"] for r in result if r["grid"] == 97}
    paired = [abs(r["paired_loss"]-low[key(r)]) for r in result if r["grid"] == 129]
    assert max(paired) < .004
    write("local-figure.csv", result)
    print(f"{len(result)} traces; max paired grid loss difference {max(paired):.6f}")
    for height in (.1, .2, .3, .5, 1., 2., 5.):
        rows = [r for r in result if abs(r["peak_sag_um"]) == height and r["grid"] == 97]
        worst = max(rows,key=lambda r:r["paired_loss"])
        print(height,{k:worst[k] for k in ("center_mm","support_radius_mm","peak_sag_um","view","paired_loss")})


if __name__ == "__main__":
    main()
