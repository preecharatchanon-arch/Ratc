"""Export the proposed optical surface and draw the independent view comparison."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from optimize import ROOT, candidate, write
from validation import read_local, frozen


def main():
    selection=read_local("selected.csv")[0]
    fixed=frozen(selection)[1]
    old,shift=candidate(float(selection["radius_mm"]))
    controls=old[1]
    radii=np.linspace(0.,19.,381)
    xy=np.column_stack((radii,np.zeros_like(radii)))
    baseline=controls[3].geometry(xy)[0]
    corrected=fixed[3].geometry(xy)[0]
    control_thickness=baseline-controls[2].geometry(xy)[0]
    final_thickness=corrected-fixed[2].geometry(xy)[0]
    assert np.array_equal(baseline[:1],corrected[:1]) and min(final_thickness)>0
    write("radial-profile.csv",[dict(r_mm=r,contact_z_mm=z,prior_exit_z_mm=b-shift,
                                     optimized_exit_z_mm=c-shift,change_um=1000*(c-b),
                                     optimized_axial_thickness_mm=t)
                               for r,z,b,c,t in zip(radii,fixed[2].geometry(xy)[0]-shift,baseline,
                                                       corrected,final_thickness,strict=True)])
    rows = [r for r in read_local("evaluation.csv") if r["grid"] == "129" and r["subset"] == "fresh"]
    cases = {}
    for row in rows:
        cases.setdefault(int(row["view"]), {})[row["design"]] = row
    assert sorted(cases) == list(range(12))

    background, ink, muted = "#f7fafc", "#173448", "#445d76"
    old_color, new_color = "#9d522a", "#087769"
    fig, ax = plt.subplots(1, 2, figsize=(12.2, 5.8), facecolor=background,
                          gridspec_kw={"width_ratios": [1.45, 1]})
    fig.subplots_adjust(left=.15, right=.95, top=.75, bottom=.18, wspace=.36)
    fig.text(.065, .92, "Off-axis contrast in the optimized −2 D patch", color=ink,
             fontsize=20, weight="bold")
    fig.text(.065, .855, "38 mm aperture  ·  12 views excluded from fitting  ·  three-wavelength simulation",
             fontsize=10.5, color=muted)

    for a in ax:
        a.set_facecolor(background)
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(labelcolor=muted)

    gaps_old, gaps_new, labels = [], [], []
    for _, designs in sorted(cases.items()):
        ref, before, after = (designs[k] for k in ("reoptimized_reference", "blueprint", "selected"))
        assert ref["status"] == before["status"] == after["status"] == "ok"
        score = float(ref["fixed"])
        gaps_old.append(float(before["fixed"]) - score)
        gaps_new.append(float(after["fixed"]) - score)
        distance = "∞" if ref["distance_mm"] == "inf" else f'{float(ref["distance_mm"]):g} mm'
        labels.append(f'{distance} · {float(ref["gaze_deg"]):g}° · {float(ref["pupil_mm"]):g} mm')

    left = ax[0]
    left.axvspan(-.030, max(.03, max(gaps_new) + .005), color="#e3f0eb")
    left.axvline(-.030, color="#568172", linestyle=":", lw=1.3)
    left.axvline(0., color="#425d73", lw=1.)
    y = np.arange(len(labels))
    left.hlines(y, np.minimum(gaps_old, gaps_new), np.maximum(gaps_old, gaps_new),
                color="#a8b8c3", lw=1.)
    left.scatter(gaps_old, y, color=old_color, s=24, label="Original blueprint", zorder=3)
    left.scatter(gaps_new, y, color=new_color, s=30, marker="D", label="Optimized patch", zorder=4)
    left.set(title="Paired difference from the refitted spectacle lens",
             xlabel="Patch score minus reference score",
             ylabel="Distance · gaze · pupil", yticks=y, yticklabels=labels)
    left.set_xlim(min(gaps_old) - .013, max(.022, max(gaps_new) + .010))
    left.invert_yaxis()
    left.tick_params(axis="y", labelsize=8.5)
    fig.legend(*left.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(.135,.024),
               ncol=2, frameon=False, fontsize=9)

    right = ax[1]
    sag = 1000 * (corrected - baseline)
    right.plot(radii, sag, color=new_color, lw=2.)
    right.fill_between(radii, 0, sag, color="#c8e4dc")
    right.grid(axis="y", alpha=.24)
    right.set_axisbelow(True)
    right.set(title="Change to the patch exit surface", xlabel="Radius from the optical axis (mm)",
              ylabel="Axial sag change (µm)", xlim=(0,19))
    right.text(.05, .88, f"Edge sag change  {sag[-1]:+.1f} µm\n"
                        f"Edge thickness  {control_thickness[-1]:.3f} → {final_thickness[-1]:.3f} mm",
               transform=right.transAxes, fontsize=9, color=muted)
    fig.text(.60, .063, "Shading marks gaps of −0.030 or better. Scores are modeled.",
             fontsize=8.5, color=muted)
    plt.rcParams["svg.hashsalt"]="lens-contrast-optimization"
    graphic=ROOT/"contrast-comparison.svg"
    fig.savefig(graphic,metadata={"Date":None})
    graphic.write_text("\n".join(line.rstrip() for line in graphic.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    main()
