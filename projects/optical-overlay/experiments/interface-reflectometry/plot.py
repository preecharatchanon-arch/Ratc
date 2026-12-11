"""Plot the thin-gap inspection screen using the saved calculations."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent


def main():
    with (ROOT / "gap-results.csv").open() as handle:
        rows = [row for row in csv.DictReader(handle)
                if row["carrier_incidence_deg"] == "0" and float(row["gap_nm"]) <= 650]
    air = [row for row in rows if row["medium"] == "air"]
    blind = next(row for row in air if row["point"] == "green_null")
    cols = (("reflectance_green", "587.56 nm", "#146765"),
            ("reflectance_blue", "486.13 nm", "#285a88"),
            ("reflectance_flat_band", "450–650 nm mean", "#9e4829"))
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8), layout="constrained")
    fig.suptitle("Reflected brightness alone can hide a thin air gap",
                 fontsize=15, weight="bold", x=0.02, ha="left")
    left, right = axes
    for column, label, color in cols:
        left.plot([float(row["gap_nm"]) for row in air], [float(row[column]) for row in air],
                  color=color, label=label)
        left.scatter(float(blind["gap_nm"]), float(blind[column]), color=color, zorder=4)
    left.axvline(float(blind["gap_nm"]), linestyle=":", color="#52617a")
    left.annotate("294 nm gap\nGreen matches direct contact", xy=(294, float(blind["reflectance_green"])),
                  xytext=(310, 0.037), fontsize=9,
                  bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.94},
                  arrowprops={"arrowstyle": "-", "color": "#52617a"})
    left.set_title("Air gap under different illuminants")
    left.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncols=3, frameon=False, fontsize=8)
    for name, label, color in (("air", "Air", "#9e4829"),
                               ("water", "Water proxy", "#285a88"),
                               ("coupling", "Coupling proxy", "#146765")):
        medium = [row for row in rows if row["medium"] == name]
        right.plot([float(row["gap_nm"]) for row in medium],
                   [float(row["reflectance_flat_band"]) for row in medium],
                   color=color, label=label)
    right.axhline(float(blind["direct_contact_r"]), linestyle=":", color="#52617a",
                  label="Direct carrier–patch contact")
    right.set_title("Gap fill under a flat 450–650 nm spectrum")
    right.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncols=2, frameon=False, fontsize=8)
    for ax in axes:
        ax.set(xlabel="Local gap thickness (nm)", ylabel="Interface reflectance",
               xlim=(0, 650), ylim=(-0.003, 0.165))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dbe4e9")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors="#334155")
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "interface-reflectometry"})
    svg = ROOT / "interface-reflectometry.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    main()
