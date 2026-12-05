"""Plot all held cases and keep the baseline available in each panel."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
with (root/"held.csv").open() as f:
    rows=list(csv.DictReader(f))
fig,ax=plt.subplots(1,2,figsize=(12,5),layout="constrained",facecolor="#faf9f6")
for panel,subset,title in zip(ax,("held","held_misalignment"),
                              ("Nominal seating","Shift and 0.25° rotation")):
    styles=[("baseline","#404e72","o"),
            ("carrier_only","#be7b51","^"),("selected","#252b2b","D")]
    for name,color,mark in styles:
        r=[a for a in rows if a["subset"]==subset and a["candidate"]==name]
        if not r:
            continue
        y=[float(a["broadband"]) if a["broadband"] else np.nan for a in r]
        panel.plot(np.arange(1,len(r)+1),y,label=name.replace("_"," "),color=color,marker=mark)
    panel.set(xlabel="Held-out viewing condition", ylabel="Three-line MTF score",
              title=title,ylim=(0,.8),xticks=range(1,13))
    panel.grid(alpha=.16)
    panel.legend(frameon=False)
    panel.spines[["top","right"]].set_visible(False)
fig.suptitle("Surface and material comparisons · −2 D sphere / −1 D cylinder")
fig.savefig(root/"surface-material-screen.png",dpi=170)
