"""Generate the −2 D seated stack diagram from the released profiles."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "experiments"
CARRIER = "#c1d8e9"
LAYER = "#f5cf8e"
PATCH = "#7bbcaf"
INK = "#213448"


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def section():
    rows = read(EXPERIMENTS / "contrast-optimization/radial-profile.csv")
    prescription = read(EXPERIMENTS / "moderate-power-prototype/surface-prescription.csv")
    carrier = {row["surface"]: row for row in prescription if row["wavelength_nm"] == "587.56"}
    r = np.array([float(row["r_mm"]) for row in rows])
    contact = np.array([float(row["contact_z_mm"]) for row in rows])
    exit_face = np.array([float(row["optimized_exit_z_mm"]) for row in rows])

    def spherical(name):
        surface = carrier[name]
        radius = float(surface["base_radius_mm"])
        vertex = float(surface["z_vertex_mm"])
        return vertex + r**2 / (radius + np.sqrt(radius**2 - r**2))

    front, rear = (spherical(name) for name in ("carrier_front", "carrier_rear"))
    np.testing.assert_allclose(contact, spherical("patch_contact"), atol=1e-10, rtol=0)
    np.testing.assert_allclose(contact - rear, contact[0] - rear[0], atol=1e-10, rtol=0)
    assert np.all(front < rear) and np.all(rear < contact) and np.all(contact < exit_face)
    signed = np.r_[-r[:0:-1], r]
    profiles = tuple(np.r_[z[:0:-1], z] for z in (front, rear, contact, exit_face))
    return signed, profiles


def main():
    r, (front, rear, contact, exit_face) = section()
    center = len(r) // 2
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "optical-overlay-nominal",
                         "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#9baab7",
                         "xtick.color": INK, "ytick.color": INK})
    fig, (main_ax, detail) = plt.subplots(
        1, 2, figsize=(9.6, 4), width_ratios=(1.85, 1), layout="constrained")
    main_ax.set_title("Seated stack · −2 D spherical", loc="left", weight="bold")
    main_ax.fill_betweenx(r, front, rear, color=CARRIER, label="Plano carrier")
    main_ax.fill_betweenx(r, rear, contact, color=LAYER)
    main_ax.fill_betweenx(r, contact, exit_face, color=PATCH, label="Corrective patch")
    main_ax.plot(front, r, color="#5b83a4", lw=1)
    main_ax.plot(rear, r, color="#a46e35", lw=1)
    main_ax.plot(exit_face, r, color="#306a60", lw=1)
    main_ax.axhline(0, color="#637888", lw=0.8, ls=":")
    main_ax.set(xlim=(-0.2, 7.1), ylim=(-20.4, 20.4), yticks=[-19, -10, 0, 10, 19],
                xlabel="Axial distance from carrier front vertex (mm)",
                ylabel="Position across aperture (mm)")
    main_ax.legend(loc="upper left", framealpha=0.94, edgecolor="none", fontsize=9)
    main_ax.annotate("", xy=(6.97, 0), xytext=(5.60, 0),
                     arrowprops={"arrowstyle": "->", "color": INK})
    main_ax.text(6.285, 0.85, "Toward pupil", ha="center", fontsize=9)

    lo, hi = rear[center], contact[center]
    detail.set_title("Center interface · magnified", loc="left", weight="bold")
    detail.axvspan(lo - 0.02, lo, color=CARRIER)
    detail.axvspan(lo, hi, color=LAYER)
    detail.axvspan(hi, hi + 0.02, color=PATCH)
    detail.annotate("", xy=(hi, 0.58), xytext=(lo, 0.58),
                    arrowprops={"arrowstyle": "<->", "color": INK})
    detail.text((lo + hi) / 2, 0.70, f"{(hi - lo) * 1000:.0f} µm",
                ha="center", weight="bold")
    detail.text((lo + hi) / 2, 0.30, "Coupling layer", ha="center", fontsize=9)
    detail.set(xlim=(lo - 0.02, hi + 0.02), ylim=(0, 1), yticks=[],
               xticks=[lo, hi], xlabel="Axial distance (mm)")
    main_ax.spines[["top", "right"]].set_visible(False)
    detail.spines[["top", "left", "right"]].set_visible(False)
    output = ROOT / "figures/nominal-section.svg"
    fig.savefig(output, metadata={"Date": None})
    output.write_text("\n".join(line.rstrip() for line in output.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    main()
