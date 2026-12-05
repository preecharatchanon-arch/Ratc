"""Render the early experiment figures from the original numerical tables."""
import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"
PALETTE = ("#516687", "#138677", "#b76b43")


def rows(study, name):
    with (EXPERIMENTS / study / name).open() as stream:
        return list(csv.DictReader(stream))


def frame(title):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained", facecolor="#f7f9fb")
    fig.suptitle(title, fontsize=14, fontweight="bold")
    for ax in axes:
        ax.set_facecolor("#f7f9fb")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.18)
        ax.set_axisbelow(True)
    return fig, axes


def ray_tracing():
    study = "three-dimensional-ray-tracing"
    data = rows(study, "field_sweep.csv")
    fig, axes = frame("3D ray tracing · Power error versus gaze angle")
    profiles = (("sphere_or_toric", "Sphere or toric"),
                ("fit_one_carrier", "Single-carrier fit"),
                ("fit_several_carriers", "Multiple-carrier fit"))
    for ax, (rx, title) in zip(axes, (("plus2", "+2 D sphere"), ("minus2_cyl_minus1", "−2 D sphere / −1 D cylinder"))):
        for (design, label), color in zip(profiles, PALETTE):
            subset = sorted((r for r in data if r["prescription"] == rx
                             and r["design"] == design and r["case"].startswith("nominal_")),
                            key=lambda r: float(r["field_deg"]))
            ax.plot([float(r["field_deg"]) for r in subset],
                    [float(r["worst_meridian_delta_D"]) for r in subset], "o-", label=label, color=color)
        ax.set(title=title, xlabel="Gaze angle (degrees)", ylabel="Worst meridian mismatch (D)")
    axes[1].legend(frameon=False, fontsize=8)
    fig.savefig(EXPERIMENTS / study / "comparison.png", dpi=155)
    plt.close(fig)


def aperture():
    study = "rotating-pupil"
    data = rows(study, "rear_aperture_extension.csv")
    fig, axes = frame("Rotating pupil · Corrective-aperture coverage")
    cases = (("held 30 deg diagonal wide", "30° diagonal"),
             ("held 35 deg wide", "35° horizontal"),
             ("35 deg wide diagonal shifted", "35° diagonal, shifted pupil"))
    for ax, (rx, title) in zip(axes, (("plus2", "+2 D sphere"), ("minus2_cyl_minus1", "−2 D sphere / −1 D cylinder"))):
        for (case, label), color in zip(cases, PALETTE):
            subset = sorted((r for r in data if r["rx"] == rx and r["case"] == case), key=lambda r: r["build"])
            ax.plot([int(r["build"].split()[0]) for r in subset],
                    [100*float(r["coverage"]) for r in subset], "o-", color=color, label=label)
        ax.set(title=title, xlabel="Corrective aperture (mm)", ylabel="Modeled pupil coverage (%)", xticks=[38, 40, 42])
    axes[0].legend(frameon=False, fontsize=8)
    fig.savefig(EXPERIMENTS / study / "comparison.png", dpi=155)
    plt.close(fig)


def mounting():
    study = "mounting-sensitivity"
    data = rows(study, "mounting_tolerances.csv")
    fig, axes = frame("Mounting sensitivity · Astigmatic overlay, challenge condition")
    sweeps = (("sweep X shift", "dx_mm", "Horizontal shift (mm)"),
              ("sweep axis", "axis_deg", "Axis rotation (degrees)"))
    for ax, (prefix, key, x_label) in zip(axes, sweeps):
        for (profile, label), color in zip((("V3 radial", "Radial profile"), ("V4 freeform", "Freeform profile")), PALETTE):
            subset = sorted((r for r in data if r["rx"] == "minus2_cyl_minus1"
                             and r["profile"] == profile and r["test"].startswith(prefix)
                             and r["mtf_phase_fixed"]), key=lambda r: float(r[key]))
            ax.plot([float(r[key]) for r in subset],
                    [float(r["mtf_phase_fixed"]) for r in subset], "o-", color=color, label=label)
        ax.set(xlabel=x_label, ylabel="Relative fixed-focus MTF")
    axes[0].legend(frameon=False, fontsize=8)
    fig.savefig(EXPERIMENTS / study / "mount_sensitivity.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    ray_tracing()
    aperture()
    mounting()
