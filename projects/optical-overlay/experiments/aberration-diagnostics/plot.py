"""Render diagnostics from the exported tables."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def main():
    a = {r["case"]:r for r in read("ablation.csv") if r["group"]=="V7"}
    spectra=[r for r in read("dispersion.csv") if r["distance_mm"]=="400"]
    fig,axes=plt.subplots(1,2,figsize=(11.3,4.5),layout="constrained",facecolor="#faf9f6")
    probes=["400mm_0deg","400mm_17deg","250mm_24deg","400mm_30deg"]
    bars=[("fixed","Locked focus","#334f76"),("remove_mean","Remove defocus","#ca8656"),
          ("remove_cylinder","Remove cylinder","#78a294"),("remove_both","Remove both","#292d42")]
    for j,(key,label,color) in enumerate(bars):
        axes[0].bar(np.arange(4)+(j-1.5)*.19,[float(a[p][key]) for p in probes],
                    label=label,color=color,width=.18)
    axes[0].set_xticks(range(4),["400 mm\n0°","400 mm\n17°","250 mm\n24°","400 mm\n30°"])
    axes[0].axhline(float(a[probes[0]]["ideal"]),linestyle=":",color="#575757",label="Ideal aperture")
    axes[0].set_title("Attributing monochromatic blur")
    for key,label,color in [("mono_avg","587.56 nm","#334f76"),("three_line_avg","Three lines","#ca8656"),
                           ("centered_three_line_avg","Three lines, aligned centers","#292d42")]:
        axes[1].plot([float(r["gaze_deg"]) for r in spectra],[float(r[key]) for r in spectra],
                     label=label,color=color,marker="o")
    axes[1].set(xlabel="Gaze angle (degrees)",title="Isolating color-dependent image shift")
    for ax in axes:
        ax.set(ylim=(0,.8),ylabel="MTF score at 20 and 45 cycles/degree")
        ax.legend(frameon=False,fontsize=8,loc="lower left")
        ax.grid(axis="y",alpha=.15)
        ax.set_axisbelow(True)
        ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Nominal seated overlay, −2 D sphere / −1 D cylinder · 5 mm pupil")
    fig.savefig(ROOT/"aberration-and-color.png",dpi=170)

if __name__=="__main__":
    main()
