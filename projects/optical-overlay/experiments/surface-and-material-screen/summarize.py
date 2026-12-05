"""Apply the frozen holdout decision and report corresponding optical metrics."""
import csv
from pathlib import Path
from statistics import median

root=Path(__file__).resolve().parent
with (root/"held.csv").open() as f:
    results=list(csv.DictReader(f))
for subset in ("held","held_misalignment"):
    old=[r for r in results if r["subset"]==subset and r["candidate"]=="baseline"]
    new=[r for r in results if r["subset"]==subset and r["candidate"]=="selected"]
    fields=("distance_mm","gaze_deg","azimuth_deg","pupil_mm")
    assert len(old)==len(new)==12
    assert all(tuple(a[k] for k in fields)==tuple(b[k] for k in fields) for a,b in zip(old,new))
    lost=sum(float(a["coverage"])>float(b["coverage"]) for a,b in zip(old,new))
    shared=[(a,b) for a,b in zip(old,new) if a["broadband"] and b["broadband"]]
    print(subset,"shared",len(shared),"losses in coverage",lost)
    for name in ("broadband","monochromatic","blue_red_arcmin"):
        x,y=zip(*[(float(a[name]),float(b[name])) for a,b in shared])
        d=[b-a for a,b in zip(x,y)]
        print(name,"median",median(x),median(y),"min",min(x),min(y),"delta range",min(d),max(d))
        if name=="broadband":
            passed=median(y)-median(x)>=.02 and min(y)-min(x)>=.01 and min(d)>=-.02 and lost==0
            print("passes nominal gate" if passed else "does not pass nominal gate")
    for a,b in shared:
        print(" ".join(a[k] for k in fields),a["broadband"],b["broadband"],
              a["blue_red_arcmin"],b["blue_red_arcmin"])
