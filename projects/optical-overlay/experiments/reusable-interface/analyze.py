"""Summarize interface repeatability and paired modeled reference comparisons."""
import csv
import gzip
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
SHAPES = ("Full correction patch", "Powered carrier + patch")


def read(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(ROOT/name, "rt", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (ROOT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def interface_table(data):
    family_keys = ("sphere_d", "design", "coupling_nd", "grid")
    mounts = defaultdict(list)
    baseline = {}
    for row in data:
        key = tuple(row[k] for k in family_keys)
        if row["radius_shift_mm"] == "0":
            assert row["status"] == "ok"
            baseline[key + (row["view"],)] = float(row["fixed"])
        else:
            mounts[key + (row["entrance_follow"], row["exit_follow"])].append(row)
    for key, rows in sorted(mounts.items()):
        assert {(int(r["radius_shift_mm"]), int(r["view"])) for r in rows} == {
            (radius, v) for radius in (-2,2) for v in range(5)}
        deltas = [baseline[key[:4]+(r["view"],)] - float(r["fixed"])
                  for r in rows if r["status"] == "ok"]
        error = max(float(r["power_error_d"]) for r in rows)
        loss = max(deltas, default=None)
        yield dict(zip((*family_keys, "entrance_follow", "exit_follow"), key),
                   scored=len(deltas), worst_power_error_d=error, worst_paired_loss=loss,
                   max_layer_um=max(float(r["max_layer_um"]) for r in rows),
                   max_thickness_change_um=max(float(r["max_thickness_change_um"]) for r in rows),
                   passes=len(deltas) == 10 and error <= .05 and loss <= .02)


def reference_table(rows):
    for sphere in ("-5","-9"):
        for subset in ("previous","new"):
            all_rows = [r for r in rows if r["sphere_d"] == sphere and r["subset"] == subset]
            ref = {r["view"]:r for r in all_rows if r["design"].startswith("Modeled meniscus")}
            assert len(ref) == {"previous": 10, "new": 12}[subset]
            for design in SHAPES:
                candidate = {r["view"]:r for r in all_rows if r["design"] == design}
                assert set(candidate) == set(ref)
                for v in ref:
                    for name in ("distance_mm","gaze_deg","azimuth_deg","pupil_mm"):
                        assert candidate[v][name] == ref[v][name]
                scores = [(float(candidate[v]["fixed"]),float(ref[v]["fixed"])) for v in ref
                          if candidate[v]["status"] == ref[v]["status"] == "ok"]
                ratio = median(a for a,b in scores)/median(b for a,b in scores)
                worst = min(a-b for a,b in scores)
                yield dict(sphere_d=sphere, subset=subset, design=design, reference=next(iter(ref.values()))["design"],
                           matched=len(scores), total=len(ref), candidate_median=median(a for a,b in scores),
                           reference_median=median(b for a,b in scores), median_ratio=ratio,
                           worst_paired_delta=worst,
                           candidate_wins=sum(a>b for a,b in scores),
                           passes=len(scores)==len(ref) and ratio>=.90 and worst>=-.030)


def plot(table, compared):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pale = "#f8fafc"
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.9), facecolor=pale)
    fig.subplots_adjust(left=.08, right=.95, top=.72, bottom=.20, wspace=.37)
    fig.text(.08,.92,"What has to flex for the correction to survive?", weight="bold", size=17, color="#182f44")
    fig.text(.08,.85,"38 mm optics · ±2 mm carrier-radius stress · matched numerical controls",
             color="#465f74", size=10)
    colors = {("-5",SHAPES[0]):"#355278", ("-5",SHAPES[1]):"#5590b0",
              ("-9",SHAPES[0]):"#157563", ("-9",SHAPES[1]):"#5eab7f"}
    for ax in axes:
        ax.set_facecolor(pale)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#dbe5ed", lw=.7)
    ax = axes[0]
    for (power,name), color in colors.items():
        series = sorted([(float(r["exit_follow"]),r["worst_paired_loss"]) for r in table
                         if r["sphere_d"]==power and r["design"]==name and r["coupling_nd"]=="1.46"
                         and r["grid"]=="129" and r["entrance_follow"]=="1.0"])
        ax.plot([100*x for x,y in series],[y for x,y in series],color=color,lw=1.7,marker="o",
                label=f'−{abs(int(power))} D · {"full patch" if name==SHAPES[0] else "split power"}')
    ax.axhline(.02,ls=":",lw=1.2,color="#525966")
    ax.set(title="Loss after changing the carrier radius", ylabel="Worst paired contrast loss",
           xlabel="Exit curvature follows entrance change (%)", xlim=(-2,103), ylim=(0,.50))
    ax.annotate("0.020 screen", xy=(46,.02), xytext=(25,.095),
                arrowprops={"arrowstyle":"-","color":"#525966"}, fontsize=8, color="#525966")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, ncol=4, loc="lower center", bbox_to_anchor=(.53,.04), frameon=False, fontsize=8.5)
    ax = axes[1]
    fresh = [r for r in compared if r["subset"]=="new"]
    for i,row in enumerate(fresh):
        key=(row["sphere_d"],row["design"])
        ax.bar(i,row["worst_paired_delta"],color=colors[key],width=.55,zorder=3)
        ax.text(i,row["worst_paired_delta"]-.013,
                f'{row["worst_paired_delta"]:.3f}',ha="center",fontsize=8,color=colors[key])
    ax.axhline(0,ls="-",lw=1,color="#a6b4bf")
    ax.axhline(-.030,ls=":",lw=1,color="#525966")
    ax.text(3.47,-.024,"−0.030 screen",ha="right",size=8,color="#525966")
    ax.set(title="Worst view against the fitted reference", ylabel="Patch score minus reference score",
           xticks=range(4), xticklabels=["−5 D\nfull","−5 D\nsplit","−9 D\nfull","−9 D\nsplit"],
           ylim=(-.22,.01))
    matplotlib.rcParams["svg.hashsalt"] = "reusable-interface-comparison"
    destination = ROOT/"comparison.svg"
    fig.savefig(destination, metadata={"Date": None})
    destination.write_text("\n".join(line.rstrip() for line in destination.read_text().splitlines())+"\n")
    plt.close(fig)


def verify_legacy_control(coarse):
    """Compare the common rigid mount against the preceding study."""
    previous = ROOT.parent/"high-minus-feasibility"/"carrier_mismatch.csv"
    with previous.open() as f:
        original = list(csv.DictReader(f))
    keys = ("sphere_d","design","distance_mm","gaze_deg","azimuth_deg","pupil_mm")
    by_key = {(r["radius_offset_mm"], *(r[k] for k in keys)):r for r in original}
    controls = [r for r in coarse if r["coupling_nd"] == "1.46"
                and r["entrance_follow"] == r["exit_follow"] == "0.0"]
    pairs = [(r, by_key[r["radius_shift_mm"], *(r[k] for k in keys)]) for r in controls]
    assert len(pairs) == len(by_key) == 60
    score_delta = max(abs(float(a["fixed"])-float(b["fixed"])) for a,b in pairs)
    power_delta = max(abs(float(a[k])-float(b[k])) for a,b in pairs for k in ("vertex_x_d","vertex_y_d"))
    assert score_delta < .004 and power_delta < 1e-10
    print(f"Rigid control against archived data: {len(pairs)} pairs, max score difference {score_delta:.6f}")


def main():
    coarse, fine = read("interface_sweep.csv.gz"), read("fine_checks.csv.gz")
    assert len(coarse) == 1100
    verify_legacy_control(coarse)
    data = coarse+fine
    keys = ("sphere_d","design","coupling_nd","radius_shift_mm","entrance_follow","exit_follow","view")
    lower = {tuple(r[k] for k in keys):r for r in fine if r["grid"]=="97"}
    errors = [abs(float(r["fixed"])-float(lower[tuple(r[k] for k in keys)]["fixed"]))
              for r in fine if r["grid"]=="129" and r["status"]=="ok"
              and lower[tuple(r[k] for k in keys)]["status"]=="ok"]
    assert len(errors) > 250 and max(errors) < .005
    print(f"{len(errors)} fine grid pairs, max difference {max(errors):.6f}")
    interface = list(interface_table(data))
    comparison = list(reference_table(read("reference_evaluation.csv")))
    write("interface_summary.csv",interface)
    write("reference_summary.csv",comparison)
    plot(interface,comparison)


if __name__ == "__main__":
    main()
