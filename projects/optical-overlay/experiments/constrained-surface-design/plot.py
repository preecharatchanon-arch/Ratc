"""Render the independent holdout and pose comparisons."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parent
with (ROOT/"validation.csv").open() as f:
    rows=list(csv.DictReader(f))

def extract(subset,name):
    return np.array([float(r["broadband"] or "nan") for r in rows
                     if r["subset"]==subset and r["candidate"]==name])

fig,ax=plt.subplots(1,2,figsize=(11.8,4.6),layout="constrained",facecolor="#fbfaf7")
x=np.arange(1,17)
labels={"V5":"Baseline", "V9":"Initial design", "V10":"Constrained design"}
for name,color,marker in (("V5","#3e5780","o"),("V9","#cc8658","s"),("V10","#1b7768","D")):
    v=extract("nominal",name)
    ax[0].plot(x,v,marker=marker,color=color,label=labels[name],markersize=4)
    if name!="V5":
        ax[1].plot(x,v-extract("nominal","V5"),marker=marker,color=color,label=labels[name],markersize=4)
ax[1].axhline(0,color="#696969",ls=":")
ax[1].axhline(-.02,color="#9b4549",ls="--",label="Paired floor")
ax[0].set(ylabel="Three-line MTF score",title="Scores on unseen viewing conditions")
ax[1].set(ylabel="MTF difference from baseline",title="Paired changes by viewing condition")
for a in ax:
    a.set(xlabel="Held-out case",xticks=x)
    a.grid(axis="y",alpha=.18)
    a.spines[["top","right"]].set_visible(False)
    a.legend(frameon=False)
fig.suptitle("Direction-constrained surface design · −2 D sphere / −1 D cylinder")
fig.savefig(ROOT/"held-out-contrast.png",dpi=170)
