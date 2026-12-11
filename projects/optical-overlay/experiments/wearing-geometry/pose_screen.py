"""Screen rigid position of wear and the finite corrected aperture of the frozen −2 D overlay."""
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from functools import partial
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "contrast-optimization"))
from validation import adjusted, frozen, read_local, reference
from screen import aim_to_plane, evaluate, eye

TARGET = (-2, -2)
DIAMETER = 38.0
REF_DIAMETER = 38.0
WIDE_REFERENCE_DIAMETER = 50.0


@dataclass(frozen=True)
class Pose:
    tilt_x_deg: float = 0.
    tilt_y_deg: float = 0.
    offset_x_mm: float = 0.
    offset_y_mm: float = 0.
    lever_change_mm: float = 0.


POSES = {
    "neutral": Pose(),
    "pitch_3": Pose(tilt_x_deg=3),
    "pitch_6": Pose(tilt_x_deg=6),
    "pitch_9": Pose(tilt_x_deg=9),
    "pitch_-6": Pose(tilt_x_deg=-6),
    "yaw_6": Pose(tilt_y_deg=6),
    "offset_y_1": Pose(offset_y_mm=1),
    "offset_y_-1": Pose(offset_y_mm=-1),
    "offset_x_1": Pose(offset_x_mm=1),
    "lever_+2": Pose(lever_change_mm=2),
    "lever_-2": Pose(lever_change_mm=-2),
    "combined": Pose(tilt_x_deg=6, tilt_y_deg=3, offset_x_mm=1, offset_y_mm=-1,
                     lever_change_mm=2),
}

VIEWS = {
    "axial_far": (np.inf, 0, 0, 5),
    "axial_near": (350, 0, 0, 5),
    "horizontal": (np.inf, 25, 0, 5),
    "vertical": (np.inf, 25, 90, 5),
    "opposite_vertical": (np.inf, 25, 270, 5),
    "near_oblique": (350, 25, 45, 5),
    "near_high": (365, 29, 90, 5.5),
}
EDGE_ANGLES = (27, 29, 31, 33, 35, 37, 39, 41)


def positioned_aim(surfaces, case, xy, check_both, diameter, aperture_center, pose):
    gaze, _, _, pupil, source = eye(case, 1, xy)
    # Preserve straight-ahead pupil position and finite target while changing the lever.
    pupil += pose.lever_change_mm * (np.array([0., 0., 1.]) - gaze)
    anchor = np.array([0., 0., surfaces[-1].z])
    translated_anchor = anchor + np.array([pose.offset_x_mm, pose.offset_y_mm, 0.])
    rotation = Rotation.from_euler("xy", [pose.tilt_x_deg, pose.tilt_y_deg],
                                   degrees=True).as_matrix()

    def local(points):
        return (points - translated_anchor) @ rotation + anchor

    return aim_to_plane(surfaces, gaze @ rotation, local(pupil),
                        None if source is None else local(source), check_both, diameter,
                        aperture_center)


def models():
    overlay = frozen(read_local("selected.csv")[0])
    control = read_local("refined-reference.csv")[0]
    refit = adjusted(reference(float(control["radius_mm"])),
                     [float(control[key]) for key in ("da4_um", "da6_um", "da8_um")])
    return {"overlay": overlay, "refitted_reference": refit}


def compute(stack, view, n, pose, diameter):
    return evaluate(stack, TARGET, view, n, diameter=diameter,
                    ray_aim=partial(positioned_aim, pose=pose))


def compare(job):
    family, case, view, name, n = job
    pose = POSES[name]
    distance, angle, azimuth, pupil = view
    overlay = compute(STACKS["overlay"], view, n, pose, DIAMETER)
    control = compute(STACKS["refitted_reference"], view, n, pose, REF_DIAMETER)
    paired = overlay["status"] == control["status"] == "ok"
    wide = {}
    if family == "aperture":
        # Enlarging a virtual boundary leaves every already-clear ray unchanged.
        wide = (control if control["status"] == "ok" else
                compute(STACKS["refitted_reference"], view, n, pose, WIDE_REFERENCE_DIAMETER))
        if wide["status"] == "trace_failure":
            raise RuntimeError(f"Wider reference failed to trace for {name}, {view}, {n}.")
        assert wide["coverage"] >= control["coverage"]
    return dict(family=family, view=case, grid=n, pose=name, **asdict(pose),
                distance_mm=distance, gaze_deg=angle, azimuth_deg=azimuth, pupil_mm=pupil,
                paired_gap=overlay["fixed"] - control["fixed"] if paired else None,
                **{f"overlay_{key}": value for key, value in overlay.items()},
                **{f"reference_{key}": value for key, value in control.items()},
                **{f"wide_reference_{key}": value for key, value in wide.items()})


def tasks():
    for n, name, (label, view) in product((97, 129), POSES, VIEWS.items()):
        yield "alignment", label, view, name, n
    for name, azimuth, pupil, angle in product(
            ("neutral", "combined"), (0, 90), (3, 5, 6), EDGE_ANGLES):
        yield "aperture", "far_sweep", (np.inf, angle, azimuth, pupil), name, 129
    for name, azimuth, pupil, angle in product(
            ("neutral", "combined"), (0, 90), (3, 5, 6), (29, 33, 37, 41)):
        yield "aperture", "far_sweep", (np.inf, angle, azimuth, pupil), name, 97


def verify():
    for name, stack in STACKS.items():
        diameter = DIAMETER if name == "overlay" else REF_DIAMETER
        for view in VIEWS.values():
            historical = evaluate(stack, TARGET, view, 65, diameter=diameter)
            neutral = compute(stack, view, 65, POSES["neutral"], diameter)
            assert historical.keys() == neutral.keys()
            for key, value in historical.items():
                if isinstance(value, str):
                    assert value == neutral[key], (name, view, key)
                else:
                    assert abs(value - neutral[key]) < 2e-9, (name, view, key)
        vertical = VIEWS["vertical"]
        reversed_pitch = compute(stack, VIEWS["opposite_vertical"], 65, POSES["pitch_-6"], diameter)
        pitch = compute(stack, vertical, 65, POSES["pitch_6"], diameter)
        assert pitch["status"] == reversed_pitch["status"] == "ok"
        np.testing.assert_allclose(pitch["fixed"], reversed_pitch["fixed"], atol=2e-10, rtol=0)
        # Rotating the whole spherical bench by −90° turns pitch about X into yaw about −Y.
        yaw = compute(stack, VIEWS["horizontal"], 65, replace(POSES["yaw_6"], tilt_y_deg=-6), diameter)
        assert yaw["status"] == "ok"
        np.testing.assert_allclose(pitch["fixed"], yaw["fixed"], atol=2e-10, rtol=0)


def write_csv(rows):
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with (ROOT / "pose-results.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_models():
    global STACKS
    STACKS = models()


def main():
    load_models()
    verify()
    print("Verified against original ray aim and signed/rotated pose identities.", flush=True)
    with ProcessPoolExecutor(max_workers=6, initializer=load_models) as pool:
        rows = list(pool.map(compare, tasks(), chunksize=2))
    if any(row[f"{side}_status"] == "trace_failure" for row in rows for side in ("overlay", "reference")):
        raise RuntimeError("At least one requested trajectory failed to converge.")
    write_csv(rows)
    print(f"Traced {len(rows)} paired pose/view/grid cases.")


if __name__ == "__main__":
    main()
