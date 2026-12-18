"""Check selected published comparisons and render the figure from the CSVs."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[1] / "figures" / "dry-gap-bench.svg"


def read_data(name):
    with (HERE / "data" / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def main():
    plt.rcParams.update({"svg.hashsalt": "optical-overlay-dry-gap", "font.family": "DejaVu Sans"})
    fig, (contrast_ax, ghost_ax) = plt.subplots(1, 2, figsize=(11.2, 4.7), layout="constrained")
    fig.patch.set_facecolor("#ffffff")
    fig.suptitle("Dry mount trade-off at −2.02 D", x=0.04, ha="left", fontsize=17, weight="bold")
    colors = {"spectacle": "#334761", "wet": "#22768a", "dry_match": "#ad552c"}
    labels = {"spectacle": "Numerical spectacle", "wet": "Wet overlay", "dry_match": "Dry overlay"}
    image_rows = read_data("registered-contrast.csv")
    registered = {
        (row["model"], row["view"]): row for row in image_rows if row["grid"] == "129"
    }
    views = ("axial_350", "distance_20", "held_distance_27_5")
    for view in views:
        wet = registered["wet", view]
        dry = registered["dry_match", view]
        assert float(wet["coverage"]) == float(dry["coverage"]) == 1.0
        assert all(abs(float(wet[metric]) - float(dry[metric])) < 0.004 for metric in ("fixed", "best"))

    focus = read_data("axial-through-focus.csv")
    for model, style in (("spectacle", "-"), ("wet", "--"), ("dry_match", ":")):
        samples = sorted((float(row["focus_d"]), float(row["contrast"]))
                         for row in focus if row["model"] == model)
        offsets, scores = zip(*samples)
        axial = registered[model, "axial_350"]
        assert abs(max(scores) - float(axial["best"])) < 1e-9
        assert abs(dict(samples)[0.0] - float(axial["fixed"])) < 1e-9
        contrast_ax.plot(offsets, scores, style, color=colors[model], lw=2.3, label=labels[model])
    contrast_ax.axvline(0, color="#85929f", lw=1, zorder=0)
    contrast_ax.set(xlim=(-0.35, 0.45), ylim=(0, 0.79), xlabel="Receiver focus offset (D)",
                    ylabel="Normalized contrast score")
    contrast_ax.set_title("Axial near contrast · 350 mm", loc="left", fontsize=12, weight="bold")
    contrast_ax.legend(loc="upper right", frameon=False, fontsize=8, labelcolor="#273849")

    ghost = read_data("ghost-budget.csv")
    ghost_ax.axvline(0.25, linestyle="--", color="#657484", lw=1,
                    label="Exploratory 0.25% screen")
    cases = (("spectacle", "uncoated", "Spectacle"), ("wet", "uncoated", "Wet overlay"),
             ("dry", "both_facing", "Dry · both faces capped"), ("dry", "uncoated", "Dry · uncoated"))
    for y, (model, mode, label) in enumerate(cases):
        values = [float(row["two_bounce_pct"]) for row in ghost
                  if (row["model"], row["mode"], row["grid"]) == (model, mode, "481")]
        assert len(values) == 3
        if model == "dry":
            assert (max(values) < 0.25) == (mode == "both_facing")
        color = colors["dry_match" if model == "dry" else model]
        ghost_ax.hlines(y, min(values), max(values), color=color, linewidth=2.5)
        ghost_ax.scatter(values, [y] * len(values), color=color, s=20, zorder=3)
        ghost_ax.annotate(f"{min(values):.3f}–{max(values):.3f}", (max(values), y),
                          xytext=(7, 0), textcoords="offset points", va="center", fontsize=9)
    ghost_ax.set(xlim=(0, 1.07), ylim=(-0.55, 3.55),
                 xlabel="Two-bounce energy / primary (%)")
    ghost_ax.set_yticks(range(len(cases)), [case[2] for case in cases])
    ghost_ax.set_title("Ghost energy · three distance views", loc="left", fontsize=12, weight="bold")
    ghost_ax.legend(loc="upper center", bbox_to_anchor=(0.52, 1.0), frameon=False, fontsize=8)

    for ax in (contrast_ax, ghost_ax):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e8edf1")
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#a4afb8")
        ax.tick_params(labelsize=9, colors="#273849")
    fig.savefig(OUTPUT, metadata={"Date": None})
    print("Verified paired contrast, focus peaks, pupil coverage and ghost screen.")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
