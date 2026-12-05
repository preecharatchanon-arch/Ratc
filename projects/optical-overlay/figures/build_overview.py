"""Generate the README overview from the archived V10 and V11 CSVs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def table(path):
    with (ROOT / path).open() as stream:
        return list(csv.DictReader(stream))


def main():
    v10 = next(row for row in table("experiments/constrained-surface-design/decision.csv")
               if row["subset"] == "nominal" and row["candidate"] == "V10")
    interfaces = table("experiments/contact-and-assembly-tolerance/interface.csv")
    adjusted = table("experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv")
    groups = [
        [row for row in interfaces if float(row["delta_radius_mm"]) == 2 and row["interface"] == "filled"],
        [row for row in adjusted if float(row["radius_delta_mm"]) == 2
         and row["adjusted"] == "True" and row["n"] == "65"],
        [row for row in interfaces if float(row["delta_radius_mm"]) == 2 and row["interface"] == "conformal"],
    ]
    assert all(len(group) == 5 for group in groups)
    low = [min(float(row["broadband"]) for row in group) for group in groups]

    background, ink = "#f7f9fb", "#132740"
    teal, slate, rust = "#087c71", "#647995", "#b15331"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink,
                         "axes.labelcolor": ink, "xtick.color": ink,
                         "ytick.color": ink, "svg.fonttype": "none", "svg.hashsalt": "optics-overview-v11"})
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.5), facecolor=background)
    fig.subplots_adjust(left=.08, right=.975, bottom=.23, top=.74, wspace=.26)
    fig.text(.08, .92, "Held-out contrast and sensitivity to the contact layer",
             fontsize=18, weight="bold")
    fig.text(.08, .85, "Simulation only  •  −2 D sphere / −1 D cylinder  •  three-line contrast",
             fontsize=10, color="#415471")

    a, b = axes
    x = np.arange(2)
    series = [[float(v10["min_a"]), float(v10["median_a"])],
              [float(v10["min_b"]), float(v10["median_b"])]]
    for offset, values, name, color in ((-.18, series[0], "Baseline", slate),
                                         (.18, series[1], "Constrained design", teal)):
        bars = a.bar(x + offset, values, .32, label=name, color=color)
        a.bar_label(bars, fmt="%.3f", color=ink, fontsize=9, padding=4)
    a.legend(frameon=False, loc="upper left", ncol=2, fontsize=9)
    a.set_xticks(x, ["Minimum", "Median"])
    a.set(title="Surface design · 16 held-out views", ylabel="MTF score")

    bars = b.bar(range(3), low, width=.55, color=[rust, teal, slate])
    b.bar_label(bars, fmt="%.3f", color=ink, fontsize=9, padding=4)
    b.set_xticks(range(3), ["Rigid, filled gap", "Rigid, adjusted power", "Fully conformal"])
    b.set(title="Contact gap · R82, minimum across 5 views", ylabel="MTF score")
    for ax in axes:
        ax.set_facecolor(background)
        ax.set_ylim(0, .51)
        ax.set_yticks(np.arange(0, .51, .1))
        ax.grid(axis="y", color="#d9e1eb", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#a6b6ca")
        ax.tick_params(length=0, labelsize=9, pad=6)
        ax.title.set_weight("bold")
        ax.title.set_fontsize(11)
    fig.text(.08, .06, "Each panel uses its own test set. R82 denotes an 82 mm front radius. Source tables are linked in the figure guide.",
             color="#415471", fontsize=9)
    fig.savefig(ROOT / "figures/research-overview.svg",
                metadata={"Date": None, "Title": "Optical overlay computational results"})


if __name__ == "__main__":
    main()
