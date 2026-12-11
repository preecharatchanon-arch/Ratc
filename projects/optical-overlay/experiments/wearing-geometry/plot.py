"""Plot fixed-receiver contrast and geometrical aperture coverage from the saved trace."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
OVERLAY = "#146765"
REFERENCE = "#9e4829"
WIDE = "#525d7a"


def main():
    with (ROOT / "pose-results.csv").open() as handle:
        rows = [row for row in csv.DictReader(handle) if row["grid"] == "129"]
    tilt_only = [row for row in rows if row["view"] == "axial_near"
                 and row["pose"] in ("neutral", "pitch_3", "pitch_6", "pitch_9")]
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.4), layout="constrained")
    fig.suptitle("Mounting angle and aperture change the −2 D comparison",
                 fontsize=15, weight="bold", x=0.02, ha="left")
    left, right = axes
    angle = [float(row["tilt_x_deg"]) for row in tilt_only]
    for column, label, color in (("overlay_fixed", "Overlay", OVERLAY),
                                  ("reference_fixed", "Refitted reference", REFERENCE)):
        left.plot(angle, [float(row[column]) for row in tilt_only], "-o",
                  color=color, label=label)
    left.set(title="Straight ahead at 350 mm · 5 mm pupil",
             xlabel="Rigid pitch (degrees)", ylabel="Fixed-receiver contrast score",
             xticks=angle, ylim=(0.32, 0.75))
    left.legend(loc="lower left", frameon=False)
    for name, pattern in (("neutral", "-"), ("combined", "--")):
        sweep = [row for row in rows if row["family"] == "aperture" and row["pose"] == name
                 and row["azimuth_deg"] == "0" and row["pupil_mm"] == "5"]
        gaze = [float(row["gaze_deg"]) for row in sweep]
        right.plot(gaze, [float(row["overlay_coverage"]) for row in sweep],
                   marker="o", linestyle=pattern, color=OVERLAY,
                   label=f"38 mm overlay · {name}")
        if name == "combined":
            right.plot(gaze, [float(row["reference_coverage"]) for row in sweep],
                       "--s", color=REFERENCE, label="38 mm reference · combined")
            right.plot(gaze, [float(row["wide_reference_coverage"]) for row in sweep],
                       "--^", color=WIDE, label="50 mm reference · combined")
    right.set(title="Horizontal distance gaze · 5 mm pupil",
              xlabel="Gaze eccentricity (degrees)", ylabel="Geometric pupil coverage",
              ylim=(-0.035, 1.055), xticks=[27, 29, 31, 33, 35, 37, 39, 41])
    right.yaxis.set_major_formatter(PercentFormatter(1))
    right.legend(loc="lower left", frameon=False, fontsize=8)
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dbe4e9")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors="#334155")
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "wearing-geometry"})
    svg = ROOT / "wearing-geometry.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    main()
