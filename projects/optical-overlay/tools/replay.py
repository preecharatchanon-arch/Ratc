"""Replay seating, held-out optics, or assembly calculations.

Run in a clean checkout. Read historical results without writing to their paths.
Use OPENBLAS_NUM_THREADS=1 on multi-core machines.
"""
import argparse
import csv
from dataclasses import replace
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def table(directory, name):
    with (directory / name).open() as stream:
        return list(csv.DictReader(stream))


def check_rows(computed, recorded, score_column="broadband", tolerance=5e-8):
    if len(computed) != len(recorded):
        raise AssertionError((len(computed), len(recorded)))
    errors = []
    view_fields = ("distance_mm", "gaze_deg", "azimuth_deg", "pupil_mm")
    for a, b in zip(computed, recorded):
        assert all(float(a[k]) == float(b[k]) for k in view_fields), (a, b)
        assert abs(float(a["coverage"]) - float(b["coverage"])) < tolerance
        av, bv = a.get(score_column), b.get(score_column)
        if av in (None, "") or bv in (None, ""):
            assert av in (None, "") and bv in (None, ""), (a, b)
        else:
            delta = abs(float(av) - float(bv))
            assert math.isfinite(delta) and delta < tolerance, (delta, a, b)
            errors.append(delta)
    return max(errors, default=0.0)


def v5(folder):
    with TemporaryDirectory(prefix="overlay-v5-") as directory:
        scratch = Path(directory)
        for name in ("budget.py", "design.py", "surface_engine.py", "tolerance.py", "mounting_surface_coefficients.csv"):
            shutil.copyfile(folder / name, scratch / name)
        subprocess.run([sys.executable, "budget.py"], cwd=scratch, check=True,
                       stdout=sys.stderr)
        expected = table(folder, "seating_budget.csv")
        replayed = table(scratch, "seating_budget.csv")
        assert len(expected) == len(replayed) == 768
        max_numeric_delta = 0.
        for old, new in zip(expected, replayed):
            assert old.keys() == new.keys()
            for key in old:
                if old[key] != new[key]:
                    error = abs(float(old[key]) - float(new[key]))
                    assert error < 1e-8, (key, old[key], new[key])
                    max_numeric_delta = max(error, max_numeric_delta)
        return {"rows": len(replayed), "max_numeric_delta": max_numeric_delta,
                "byte_identical": (folder / "seating_budget.csv").read_bytes()
                == (scratch / "seating_budget.csv").read_bytes()}


def v10(folder):
    import numpy as np
    from redesign import NEUTRAL, evaluate
    from robust import DEV, HELD, read_designs

    a, b = read_designs()
    spec = table(folder, "selected_surface.csv")[0]
    coeff = np.array([float(spec[key]) / 1000
                      for key in ("a4_um", "a6_um", "aniso_um", "cross_um")])
    curvatures = tuple(float(spec[k]) for k in ("extra_x_mm_inverse", "extra_y_mm_inverse"))
    c = replace(a, name=spec["candidate"], coeff=coeff, curvatures=curvatures)
    rows = table(folder, "validation.csv")
    assert len(set(HELD)) == 16
    assert set(HELD).isdisjoint(DEV)
    scores = {}
    errors = []
    for design in (a, b, c):
        computed = evaluate(design, HELD, 97, "nominal", NEUTRAL)
        expected = [r for r in rows if r["candidate"] == design.name and r["subset"] == "nominal"]
        errors.append(check_rows(computed, expected))
        assert all(r["coverage"] == 1 for r in computed)
        scores[design.name] = np.array([r["broadband"] for r in computed])
    delta = scores["V10"] - scores["V5"]
    summary = {name: {"min": float(x.min()), "median": float(np.median(x))}
               for name, x in scores.items()}
    assert summary["V10"]["min"] - summary["V5"]["min"] >= .01
    assert summary["V10"]["median"] - summary["V5"]["median"] >= .02
    assert delta.min() >= -.02
    return {"rows": 48, "max_mtf_score_delta": max(errors), "held_out_gains": int(sum(delta > 0)),
            "worst_paired_delta": float(delta.min()), "score_by_design": summary}


def v11(folder):
    from compensate import inspect
    from interface import task
    from refine import FRESH, maximum
    from sensitivity import compare, run_tasks

    interface_rows = table(folder, "interface.csv")
    controls = []
    scores = {}
    for kind in ("conformal", "filled", "air"):
        observed = task((2, kind))
        frozen = [r for r in interface_rows if r["delta_radius_mm"] == "2" and r["interface"] == kind]
        controls.append(check_rows(observed, frozen))
        assert max(abs(float(a["rx_x_d"]) - float(b["rx_x_d"]))
                   for a, b in zip(observed, frozen)) < 1e-8
        scores[kind] = {"power_x_d": float(observed[0]["rx_x_d"]),
                        "min_mtf": min(r["broadband"] for r in observed)}
    adjusted = inspect((2, True, 65))
    frozen_adjusted = [r for r in table(folder, "carrier_specific_compensation.csv")
                       if r["radius_delta_mm"] == "2" and r["adjusted"] == "True" and r["n"] == "65"]
    controls.append(check_rows(adjusted, frozen_adjusted))
    scores["power_adjusted"] = {"min_mtf": min(r["broadband"] for r in adjusted)}

    cases = [(r["mode"], {k: float(v) for k, v in r.items() if k != "mode"})
             for r in table(folder, "revised_joint_settings.csv")]
    assert len(cases) == 32 and len(FRESH) == 4
    raw = run_tasks([("nominal", {}, 97, FRESH)] + [(name, settings, 97, FRESH) for name, settings in cases])
    loss = {name: float(maximum(compare(rows, raw[0])))
            for (name, _), rows in zip(cases, raw[1:], strict=True)}
    frozen_fine = [r for r in table(folder, "revised_joint.csv") if r["n"] == "97"]
    fine_modes = {r["mode"] for r in frozen_fine}
    assert fine_modes and fine_modes.issubset(loss)
    for (name, _), rows in zip(cases, raw[1:], strict=True):
        if name in fine_modes:
            check_rows(rows, [r for r in frozen_fine if r["mode"] == name])
    assert len(loss) == 32
    outcomes = {}
    for row in table(folder, "revised_joint_decision.csv"):
        group = row["candidate"]
        values = [v for k, v in loss.items() if k.startswith(group + "/")]
        passed = sum(v <= .02 for v in values)
        assert len(values) == int(row["total"]) and passed == int(row["passed"]), group
        outcomes[group] = {"passed": passed, "tested": len(values), "worst_loss": max(values)}
    assert set(outcomes) == {"targeted", "uniform_040"}
    return {"interface_rows": 20, "interface_max_mtf_score_delta": max(controls),
            "r82_interface": scores, "joint_rows_all_at_97": len(cases) * len(FRESH),
            "matched_archived_joint_rows_at_97": len(frozen_fine),
            "joint_scenarios": outcomes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("seating", "held-out", "assembly"))
    args = parser.parse_args()
    studies = {"seating": ("seating-tolerance", v5),
               "held-out": ("constrained-surface-design", v10),
               "assembly": ("contact-and-assembly-tolerance", v11)}
    subdir, replay = studies[args.version]
    folder = ROOT / "experiments" / subdir
    sys.path.insert(0, str(folder))
    results = {"python": platform.python_version(),
               "dependencies": {name: importlib.metadata.version(name) for name in ("numpy", "scipy")}}
    results.update(replay(folder))
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
