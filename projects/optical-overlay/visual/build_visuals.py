"""Render the modeled optical stack and exact exit-surface differences.

The inputs are the published coefficients and held-out CSV. For each view,
trace the pupil rim and chief ray to surface 3 (the patch-to-air interface).
"""
import csv
import json
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "experiments" / "constrained-surface-design"
sys.path.insert(0, str(STUDY))
from redesign import CASE, at_case, shape
from robust import read_designs
from design import aim


def read(name):
    with (STUDY / name).open() as stream:
        return list(csv.DictReader(stream))


def data():
    baseline, _ = read_designs()
    row = read("selected_surface.csv")[0]
    selected = replace(
        baseline, name="Constrained design",
        coeff=np.array([float(row[k]) / 1000 for k in ("a4_um", "a6_um", "aniso_um", "cross_um")]),
        curvatures=tuple(float(row[k]) for k in ("extra_x_mm_inverse", "extra_y_mm_inverse")),
    )
    a, b = shape(baseline), shape(selected)
    radius = baseline.build.diameter / 2
    theta = np.linspace(0, 2*np.pi, 96, endpoint=False)
    dirs = np.column_stack((np.cos(theta), np.sin(theta)))
    view_rows = [row for row in read("validation.csv") if row["subset"] == "nominal"]
    cases = []
    baseline_rows = [r for r in view_rows if r["candidate"] == baseline.name]
    selected_rows = [r for r in view_rows if r["candidate"] == row["candidate"]]
    for original, refined in zip(baseline_rows, selected_rows, strict=True):
        keys = ("distance_mm", "gaze_deg", "azimuth_deg", "pupil_mm")
        cond = [float(original[k]) for k in keys]
        assert cond == [float(refined[k]) for k in keys]
        case = at_case(cond, CASE.wavelength)
        coords = np.vstack(([0, 0], dirs*cond[-1]/2))
        footprints = []
        for design in (baseline, selected):
            view_surfaces = shape(design, case)
            _, _, _, _, hits = aim(view_surfaces, case, coordinates=coords, aperture_surface=3)
            assert np.isfinite(hits).all() and (np.linalg.norm(hits, axis=1) <= radius).all()
            z = view_surfaces[-1].geometry(hits)[0]
            footprints.append(np.column_stack((hits, z)).round(6).tolist())
        scores = [float(r["broadband"]) for r in (original, refined)]
        cases.append(dict(distance=cond[0] if np.isfinite(cond[0]) else None,
                          field=cond[1], azimuth=cond[2], pupil=cond[3],
                          footprints=footprints, scores=scores))
    assert len(cases) == 16
    peak_index = int(np.argmax([c["scores"][1]-c["scores"][0] for c in cases]))
    worst_index = int(np.argmin([c["scores"][1]-c["scores"][0] for c in cases]))
    # Resolve edge extrema independently from the interactive display mesh.
    q = np.linspace(0, 2*np.pi, 2048, endpoint=False)
    fine = (np.linspace(0, radius, 257)[:, None, None] *
            np.column_stack((np.cos(q), np.sin(q)))[None]).reshape(-1, 2)
    assert all(np.array_equal(u.geometry(fine)[0],v.geometry(fine)[0]) for u,v in zip(a[:3],b[:3]))
    dz = (b[-1].geometry(fine)[0]-a[-1].geometry(fine)[0])*1000
    lo, hi = float(dz.min()), float(dz.max())
    assert np.isfinite(dz).all()
    return a,b,radius,cases,peak_index,worst_index,(lo,hi)


def static_figure(a,b,radius,cases,peak,worst,limits):
    ink,steel,teal = "#19293b","#516d90","#138379"
    bg = "#f7f9fc"
    fig, (sag, face) = plt.subplots(1,2,figsize=(11.9,5.5),facecolor=bg,
                                   gridspec_kw=dict(width_ratios=[1.04,1]))
    fig.subplots_adjust(left=.09,right=.94,bottom=.19,top=.78,wspace=.3)
    fig.text(.09,.92,"Where the corrective surface changes",fontsize=21,weight="bold",color=ink)
    fig.text(.09,.853,"38 mm rear-mounted patch · −2 D sphere / −1 D cylinder · simulated geometry",
             fontsize=11,color="#485b71")
    for ax in (sag,face):
        ax.set_facecolor(bg)
        ax.spines[["top","right"]].set_visible(False)
    x = np.linspace(-radius,radius,301)
    q = np.column_stack((x,np.zeros_like(x)))
    z = [s.geometry(q)[0] for s in b]
    sag.fill_between(x,z[0],z[1],color="#c4d7eb",label="Carrier")
    sag.fill_between(x,z[2],z[3],color="#94d3c4",label="Corrective patch")
    sag.plot(x,z[1],c=steel,lw=1,ls="--")
    sag.plot(x,z[2],c=steel,lw=1)
    sag.plot(x,z[3],c=teal,lw=1.7,label="Exit surface")
    sag.annotate("Only this surface was refitted",xy=(13,z[3][253]),xytext=(-16,5.05),
                 arrowprops=dict(arrowstyle="->",color=teal),color=ink,fontsize=9)
    sag.annotate("20 µm axial contact layer",xy=(0,2.01),xytext=(-15,.58),
                 arrowprops=dict(arrowstyle="->",color=steel),color=ink,fontsize=8.5)
    sag.set(xlabel="X at Y = 0 (mm)",ylabel="Axial Z (mm)",title="Cross-section at the design wavelength",ylim=(-.25,6.1))
    sag.legend(loc="upper center",bbox_to_anchor=(.5,-.19),ncol=3,fontsize=8,frameon=False)
    yy,xx = np.mgrid[-radius:radius:361j,-radius:radius:361j]
    xy = np.column_stack((xx.ravel(),yy.ravel()))
    delta = (b[-1].geometry(xy)[0]-a[-1].geometry(xy)[0]).reshape(xx.shape)*1000
    delta[xx*xx+yy*yy>radius*radius] = np.nan
    img = face.imshow(delta,extent=(-radius,radius,-radius,radius),origin="lower",
                      cmap="viridis",vmin=limits[0],vmax=limits[1],interpolation="nearest")
    fig.colorbar(img,ax=face,shrink=.86,label="Exit sag change (µm)")
    face.add_patch(Circle((0,0),radius,fill=False,lw=1,color=ink))
    for label,i,color in (("A",peak,"#fff2b4"),("B",worst,"#f4a9b4")):
        f = np.array(cases[i]["footprints"][1])[:,:2]
        rim = np.vstack((f[1:],f[1]))
        face.plot(*rim.T,color=color,lw=1.6)
        face.scatter(*f[0],s=13,c=color,edgecolors=ink)
        face.annotate(label,f[0],xytext=(8,8),textcoords="offset points",color=ink,
                      bbox=dict(boxstyle="round,pad=.24",facecolor=color,edgecolor="none"),fontsize=8)
    face.set(xlabel="X (mm)",ylabel="Y (mm)",title="Constrained surface minus baseline")
    message = []
    for label,i in (("A",peak),("B",worst)):
        c = cases[i]
        distance=f'{c["distance"]:g} mm' if c["distance"] is not None else "infinity"
        message.append(f'{label}  {distance}, {c["field"]:g}° gaze, {c["azimuth"]:g}° azimuth: '
                       f'{c["scores"][0]:.3f} → {c["scores"][1]:.3f}')
    fig.text(.55,.044,"\n".join(message)+"\nOutlines: traced pupil rim at the exit surface.",fontsize=8.5,color=ink)
    fig.savefig(ROOT/"figures/lens-geometry.png",dpi=165)
    plt.close(fig)


def main():
    a,b,radius,cases,peak,worst,limits = data()
    static_figure(a,b,radius,cases,peak,worst,limits)
    radii = np.linspace(0,radius,19)
    angles = np.linspace(0,2*np.pi,72,endpoint=False)
    xy = (radii[:,None,None]*np.column_stack((np.cos(angles),np.sin(angles)))[None]).reshape(-1,2)
    surfaces = [s.geometry(xy)[0].round(8).tolist() for s in [*a,b[-1]]]
    payload = json.dumps(dict(radius=radius, rings=len(radii), segments=len(angles),
                              points=xy.round(6).tolist(), surfaces=surfaces,
                              cases=cases, peak=peak, worst=worst, limits=limits),
                         allow_nan=False,separators=(",",":"))
    template = (ROOT/"visual/lens-explorer.template.html").read_text()
    assert template.count("__LENS_DATA__")==1
    (ROOT/"visual/lens-explorer.html").write_text(template.replace("__LENS_DATA__",payload))
    print(f"16 paired views; exit-surface change {limits[0]:.4f} to {limits[1]:.4f} µm")


if __name__=="__main__":
    main()
