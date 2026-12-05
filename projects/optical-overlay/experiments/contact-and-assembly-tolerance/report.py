"""Summarize optical and geometry probes from their exported tables."""
import csv
from collections import defaultdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parent

def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def main():
    screen=read("single_factor_summary.csv")
    joint=read("joint.csv")
    optics=read("interface.csv")
    geometry=read("contact_geometry.csv")
    groups=list(dict.fromkeys(a["mode"] for a in screen))
    names=["Base radius","Base radius, recal.","Common power","Opposed power",
           "Freeform blend","Translation","Rotation","Gap wedge"]
    assert len(groups)==len(names)
    fig,ax=plt.subplots(2,2,figsize=(12,8),layout="constrained",facecolor="#f9faf8")
    x=np.arange(len(groups))
    for k,level in enumerate((0,1,2,3)):
        worst=[]
        for name in groups:
            rows=[r for r in screen if r["mode"]==name]
            worst.append(max(float(r["max_loss"]) for r in rows[2*level:2*level+2]))
        ax[0,0].bar(x+(k-1.5)*.19,worst,.18,label=f"Level {level+1}")
    ax[0,0].axhline(.02,color="#ac5261",ls="--",label="Score-loss limit")
    ax[0,0].set_xticks(x,names,rotation=32,ha="right")
    ax[0,0].set(title="Worst loss by one-factor stress",ylabel="Drop in three-line MTF score")
    ax[0,0].legend(frameon=False,fontsize=8)
    j=defaultdict(list)
    for r in joint:
        if r["n"]=="65":
            j[r["mode"]].append(float(r["loss"]) if r["loss"] else 1.)
    for part,color in (("1","#345b82"),("0.5","#df996b")):
        v=sorted(max(value) for key,value in j.items() if key.split("_")[0]==part)
        ax[0,1].plot(np.arange(1,17),v,"o-",label=f"Scale {part}",color=color,ms=4)
    ax[0,1].axhline(.02,color="#ac5261",ls="--")
    ax[0,1].set(title="Combined alignment and shape errors",xlabel="Ranked sign scenario",
                ylabel="Worst paired score loss within scenario")
    ax[0,1].legend(frameon=False)
    gx=np.array([float(r["delta_front_radius_mm"]) for r in geometry])
    for key,label,color in (("floated_center_gap_um","Center gap","#345b82"),
                            ("floated_edge_gap_um","Edge gap","#cd895e")):
        ax[1,0].plot(gx,[float(r[key]) for r in geometry],"o-",label=label,color=color,ms=4)
    ax[1,0].set(title="Rigid patch lifted to maintain 20 µm minimum",
                xlabel="Base front-radius deviation (mm)",ylabel="Axial gap (µm)")
    ax[1,0].legend(frameon=False)
    for kind,color in (("conformal","#315477"),("filled","#4f8b7c"),("air","#c28656")):
        pts=[r for r in optics if r["interface"]==kind and r["gaze_deg"]=="0"]
        ax[1,1].plot([float(r["delta_radius_mm"]) for r in pts],
                     [float(r["broadband"] or "nan") for r in pts],"o-",label=kind,color=color,ms=4)
    ax[1,1].set(title="Gap fill changes optical behavior",xlabel="Base front-radius deviation (mm)",
                ylabel="Axial near three-line MTF")
    ax[1,1].legend(frameon=False)
    for a in ax.flat:
        a.grid(axis="y",alpha=.17)
        a.spines[["top","right"]].set_visible(False)
    fig.suptitle("Overlay tolerance and contact geometry",fontsize=15)
    fig.savefig(ROOT/"contact-and-assembly.png",dpi=170)

if __name__=="__main__":
    main()
