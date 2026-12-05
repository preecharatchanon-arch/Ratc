"""Illustrate the common receiver's best-focus and image results."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def main():
    sweep = read("principal_sweep.csv")
    pairs = read("paired_receiver.csv")
    psf = np.load(ROOT/"principal_psf.npz")
    fig = plt.figure(figsize=(12,7.6),layout="constrained",facecolor="#f9faf8")
    grid = fig.add_gridspec(2,4,height_ratios=[1.6,1])
    ax = fig.add_subplot(grid[0,:2])
    names = ["overlay","legacy","matched_rear","distinct_meniscus"]
    titles = ["Overlay","Baseline reference","Rear-aligned baseline","Different meniscus"]
    colors = ["#161e34","#2469a0","#168379","#c97136"]
    for name,color,title in zip(names,colors,titles):
        rows = [r for r in sweep if r["specimen"]==name]
        x = np.array([float(r["added_curvature_d"]) for r in rows])
        y = np.array([float(r["score"]) for r in rows])
        ax.plot(x,y,color=color,label=title)
        i = np.argmax(y)
        ax.scatter(x[i],y[i],color=color,s=18)
    ax.axvline(0,color="#7a7a7a",ls=":")
    ax.set(xlim=(-.19,.19),xlabel="Added pupil curvature (D)",ylabel="MTF score",
           title="Same receiver · 400 mm, 17°, 5 mm pupil")
    ax.legend(loc="lower left",frameon=False,fontsize=8)
    ax.grid(alpha=.16)
    ax = fig.add_subplot(grid[0,2:])
    cases = list(dict.fromkeys(r["case"] for r in pairs))
    for i,case in enumerate(cases):
        deltas = np.array([float(r["overlay_minus_ref_best_focus_d"]) for r in pairs if r["case"]==case])
        ax.plot([min(deltas),max(deltas)],[i,i],color="#a9bdc8",lw=4,zorder=1)
        ax.scatter(deltas,np.full(len(deltas),i),s=15,color="#235789",zorder=2)
    ax.axvline(0,color="#7a7a7a",ls=":")
    ax.set_yticks(range(len(cases)),[c.replace("_"," · ").replace("deg","°") for c in cases],fontsize=8)
    ax.invert_yaxis()
    ax.set(xlabel="Overlay best focus minus reference best focus (D)",
           title="Spread across comparator specifications")
    ax.grid(axis="x",alpha=.16)
    axis = psf["axis_arcmin"]
    extent = [axis[0],axis[-1],axis[0],axis[-1]]
    for i,(name,title) in enumerate(zip(names,titles)):
        ax = fig.add_subplot(grid[1,i])
        image = ax.imshow(psf[name],origin="lower",extent=extent,cmap="magma",vmin=0,vmax=1)
        ax.set(title=title,xlabel="arcmin",ylabel="arcmin" if i==0 else "",
               xlim=(-2.5,2.5),ylim=(-2.5,2.5))
    fig.colorbar(image,ax=fig.axes[-4:],label="Intensity / ideal peak",shrink=.8)
    fig.suptitle("Refocus sweep and centered point images at locked focus",fontsize=16)
    fig.savefig(ROOT/"common-receiver.png",dpi=175)

if __name__=="__main__":
    main()
