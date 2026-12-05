"""Render the through-focus results and principal comparison from the exported CSV."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
COLORS = ["#235789", "#d47a2a", "#3f8068"]

def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def main():
    sweeps = read("through_focus.csv")
    frequency = read("mtf_frequency.csv")
    summary = read("summary.csv")
    refs = ["legacy", "matched_rear", "distinct_meniscus"]
    titles = ["Baseline comparator", "Same lens, rear vertex aligned", "Different meniscus, rear vertex aligned"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), facecolor="#faf9f6", layout="constrained")
    for ax, ref, title in zip(axes.flat, refs, titles):
        rows = [r for r in sweeps if r["case"]=="near_oblique" and r["reference"]==ref]
        focus = [float(r["compensation_d"]) for r in rows]
        for key, label, color in zip(["eig1","eig2","min_legacy"],
                                     ["Principal direction 1","Principal direction 2","Worst of four directions"], COLORS):
            ax.plot(focus,[float(r[key]) for r in rows],label=label,color=color)
        row = next(r for r in summary if r["case"]=="near_oblique" and r["reference"]==ref and r["grid"]=="129")
        ax.axvline(0,color="#232422",linestyle=":",lw=1.2,label="Fixed focus")
        ax.scatter(float(row["common_d"]),float(row["best_common"]),color=COLORS[-1],zorder=3)
        ax.set(xlabel="Added isotropic wavefront curvature (D)",ylabel="Relative MTF at 49 cycles/degree",
               title=title,ylim=(0,.625))
    ax = axes[1,1]
    for state, label, color in zip(["fixed","best_common","both_quadratics_removed"],
                                  ["Fixed","Best common focus","Both quadratic terms removed"],COLORS):
        rows = [r for r in frequency if r["reference"]=="legacy" and
                r["case"]=="near_oblique" and r["state"]==state]
        ax.plot([float(r["cycles_per_degree"]) for r in rows],
                [float(r["min_legacy"]) for r in rows],label=label,color=color)
    ax.axvline(49,color="#232422",ls=":",lw=1)
    ax.set(xlabel="Spatial frequency (cycles/degree at pupil)",ylabel="Worst of four relative MTF directions",
           title="Baseline comparator across spatial frequencies",ylim=(0,1.03))
    ax.legend(loc="upper right", frameon=False,fontsize=8)
    axes[0,0].legend(loc="lower left", frameon=False,fontsize=8)
    for ax in axes.flat:
        ax.grid(alpha=.18)
        ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Nominal overlay · −2 D sphere / −1 D cylinder\n400 mm from pivot, 17° gaze, 5 mm pupil, 587.56 nm",fontsize=15)
    fig.savefig(ROOT/"through-focus.png",dpi=180)

if __name__ == "__main__":
    main()
