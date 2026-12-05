"""Regenerate the report tables and figure from the saved numerical screen."""
from collections import Counter
import csv
from pathlib import Path
from statistics import median
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DESIGNS = ("Full correction patch", "High-index patch", "Powered carrier + patch")
COLORS = ("#344d68", "#a45937", "#188170")


def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def records():
    rows = read("optical.csv")
    geometry = read("geometry.csv")
    panels = []
    for species in DESIGNS:
        for power in (-2, -5, -9):
            profile = [r for r in rows if r["design"] == species and float(r["sphere_d"]) == power]
            repeat = [r for r in profile if r["grid"] == "129"]
            base = [r for r in profile if r["grid"] == "97"]
            assert len(base) == 12 and len(repeat) == 2
            keys = ("distance_mm", "gaze_deg", "azimuth_deg", "pupil_mm")
            lookup = {tuple(row[k] for k in keys): row for row in base}
            for row in repeat:
                prior = lookup[tuple(row[k] for k in keys)]
                rows_ok = row["status"] == prior["status"] == "ok"
                if rows_ok:
                    print("Grid", power, species, row["gaze_deg"],
                          f'{abs(float(row["fixed"])-float(prior["fixed"])):.5f}')
            matched = [r for r in base if float(r["gaze_deg"]) <= 30]
            valid = [r for r in matched if r["status"] == "ok"]
            assert len(matched) == 10
            thick = next(float(r["edge_max_mm"]) for r in geometry
                         if r["design"] == species and float(r["sphere_d"]) == power)
            entry = {"design": species, "power": power, "edge": thick, "scored": len(valid)}
            if len(valid) == len(matched):
                scores = [float(r["fixed"]) for r in valid]
                entry.update(minimum=min(scores), median=median(scores))
            panels.append(entry)
    return rows, panels


def plot(panels, fitted):
    from matplotlib.ticker import MultipleLocator
    ink, muted, background = "#1a3145", "#455e72", "#f8fafc"
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.6), facecolor=background)
    fig.subplots_adjust(left=.08, right=.96, top=.69, bottom=.23, wspace=.30)
    fig.text(.08, .92, "Scaling the removable correction", fontsize=20, color=ink, weight="bold")
    fig.text(.08, .83, "38 mm aperture · −1 D cylinder at each power · modeled assemblies",
             color=muted, fontsize=10.5)
    for ax in axes:
        ax.set_facecolor(background)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=muted)
        ax.grid(axis="y", color="#dce7ee", lw=.8)
        ax.set_xticks([2, 5, 9], ["−2 D", "−5 D", "−9 D"])
    axes[0].set(title="Patch edge thickness before fitting", ylabel="Thickness (mm)")
    axes[0].set_ylim(0, 6)
    axes[0].yaxis.set_major_locator(MultipleLocator(1))
    axes[1].set(title="Worst simulated contrast across 10 views", ylabel="Fixed-receiver score (0–1)")
    axes[1].set_ylim(0, .27)
    axes[1].yaxis.set_major_locator(MultipleLocator(.05))
    for color, species, marker in zip(COLORS, DESIGNS, ("o", "D", "s"), strict=True):
        points = [p for p in panels if p["design"] == species]
        power = [-p["power"] for p in points]
        axes[0].plot(power, [p["edge"] for p in points], "-", marker=marker, color=color, lw=2, label=species)
        axes[1].plot(power, [p.get("minimum", float("nan")) for p in points], "-", marker=marker, color=color, lw=2)
        for d, point in zip(power, points, strict=True):
            if point["scored"] < 10:
                axes[1].plot(d, 0, marker=marker, markerfacecolor="none", color=color, clip_on=False)
    for species, color in ((DESIGNS[0], COLORS[0]), (DESIGNS[2], COLORS[2])):
        result = fitted[species]
        axes[1].plot([-p for p in result], list(result.values()), color=color,
                     marker="^", ls="--", lw=1.5)
    axes[1].text(.04, .87, "Dashed lines show fitted surfaces", fontsize=8,
                 transform=axes[1].transAxes, color=muted, va="top")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3,
               frameon=False, bbox_to_anchor=(.53, .075), fontsize=9)
    if any(p["scored"] < 10 for p in panels):
        fig.text(.08, .029, "Open markers indicate an incomplete set of scored views.", color=muted, fontsize=8.5)
    matplotlib.rcParams["svg.hashsalt"] = "optical-overlay-high-minus"
    output = ROOT/"high-minus-comparison.svg"
    fig.savefig(output, metadata={"Date": None})
    output.write_text("\n".join(line.rstrip() for line in output.read_text().splitlines()) + "\n")
    plt.close(fig)


def main():
    rows, panels = records()
    for item in panels:
        print(item)
    for power in (-5, -9):
        for design in dict.fromkeys(r["design"] for r in rows):
            result = [r for r in rows if r["design"] == design and float(r["sphere_d"]) == power
                      and r["grid"] == "97" and float(r["gaze_deg"]) <= 30]
            valid = [float(r["fixed"]) for r in result if r["status"] == "ok"]
            extrema = (min(valid), median(valid)) if valid else ()
            print(power, design, Counter(r["status"] for r in result), extrema)
    evaluations = read("freeform_evaluation.csv")
    fitted = {design: {} for design in (DESIGNS[0], DESIGNS[2])}
    for power in (-5, -9):
        for design in (DESIGNS[0], DESIGNS[2]):
            records_here = [r for r in evaluations if float(r["sphere_d"]) == power and r["design"] == design]
            initial, selected = records_here[:10], records_here[10:]
            assert len(initial) == len(selected) == 10
            pairs = [(float(a["fixed"]),float(b["fixed"])) for a,b in zip(initial,selected,strict=True)
                     if a["status"] == b["status"] == "ok"]
            if len(pairs) == 10:
                fitted[design][power] = min(b for a, b in pairs)
            print("freeform", power, design, selected[0]["fraction"], len(pairs),
                  [min(a for a,b in pairs),min(b for a,b in pairs),min(b-a for a,b in pairs)]
                  if pairs else [])
    plot(panels, fitted)


if __name__ == "__main__":
    main()
