"""Export the selected bench model in a local machining datum and draw its section."""
from dataclasses import replace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from prototype import ROOT, read, write, device, form, from_record, vertex_power, PUPIL_Z, WL
from spacing import placed


def export():
    chosen=read("prototype_selection.csv")[0]
    power=int(chosen["sphere_d"])
    diameter=float(chosen["diameter_mm"])
    shift=float(chosen["shift_mm"])
    frozen=next(r for r in read("frozen.csv") if r["sphere_d"]==str(power) and r["design"]=="silicone")
    _,kind,radius,coeff=from_record(frozen)
    stacks=placed(form(device(power,kind,radius),coeff),power,shift)
    green=stacks[1]
    local=[replace(s,z=s.z-shift) for s in green]
    names=("carrier_front","carrier_rear","patch_contact","patch_exit")
    rows=[]
    for wavelength, stack in zip(WL,stacks,strict=True):
        for name,s in zip(names,stack,strict=True):
            rows.append(dict(surface=name,wavelength_nm=wavelength,z_vertex_mm=s.z-shift,
                             curvature_mm_inv=s.cx,base_radius_mm=1/s.cx,
                             n_before=s.n0,n_after=s.n1,a4_mm_at_12_mm=s.a4,a6_mm_at_12_mm=s.a6))
    write("surface-prescription.csv",rows)
    r=np.linspace(0,diameter/2,301)
    points=np.column_stack((r,np.zeros_like(r)))
    surfaces=np.stack([s.geometry(points)[0] for s in local])
    assert np.all(np.diff(surfaces,axis=0)>0)
    write("radial-profile.csv",[dict(radius_mm=q, **dict(zip((n+"_z_mm" for n in names),z)))
                                for q,z in zip(r,surfaces.T,strict=True)])
    edge=surfaces[3,-1]-surfaces[2,-1]
    vertex=vertex_power(green,0)
    spacing=PUPIL_Z-green[-1].z
    assert np.allclose(np.diff(surfaces[:,0]),[2,.02,1.05],rtol=0,atol=1e-10)
    plot(local, diameter, edge, vertex, spacing, power)


def plot(stack, diameter, edge, vertex, spacing, power):
    background,ink,grey,green="#f8fafc","#173248","#50677c","#1d796b"
    fig,ax=plt.subplots(figsize=(10.8,5.4),facecolor=background)
    fig.subplots_adjust(left=.10,right=.92,bottom=.16,top=.70)
    ax.set_facecolor(background)
    fig.text(.10,.91,f"Bench prototype · {abs(power):g} D minus sphere",fontsize=21,color=ink,weight="bold")
    fig.text(.10,.84,"Rear-mounted corrective element · section through the optical axis",
             color=grey,fontsize=11)
    x=np.linspace(-diameter/2,diameter/2,451)
    xy=np.column_stack((x,np.zeros_like(x)))
    z=[s.geometry(xy)[0] for s in stack]
    ax.fill_between(x,z[0],z[1],color="#b7cee3")
    ax.fill_between(x,z[2],z[3],color="#80c7b7")
    ax.plot(x,z[1],ls="--",lw=1,color="#75562d")
    ax.plot(x,z[3],lw=1.6,color=green)
    ax.set(xlabel="Distance from optical axis (mm)",ylabel="Axial Z from carrier front vertex (mm)",
           xlim=(-diameter*.66,diameter*.68),ylim=(-.44,max(z[3])+.95))
    ax.annotate("Plano carrier · 2.00 mm at center",xy=(-8,1.9),xytext=(-diameter*.64,-.15),
                arrowprops=dict(arrowstyle="->",lw=.9,color=grey),fontsize=9,color=ink)
    ax.annotate("20 µm modeled coupling layer",xy=(0,2.01),xytext=(-diameter*.64,4.52),
                arrowprops=dict(arrowstyle="->",lw=.9,color=grey),fontsize=9,color=ink)
    ax.annotate(f"Patch · 1.05 mm center / {edge:.2f} mm edge",xy=(8,3.19),xytext=(.20,5.40),
                arrowprops=dict(arrowstyle="->",lw=.9,color=green),fontsize=9,color=ink)
    fig.text(.92,.92,f"Clear aperture Ø{diameter:g} mm\nExit vertex → pupil {spacing:.2f} mm\n"
            f"Calculated rear vertex {vertex:.3f} D",ha="right",va="top",
            fontsize=9,color=grey,bbox=dict(boxstyle="round,pad=.55",fc="#edf3f7",edgecolor="none"))
    ax.spines[["top","right"]].set_visible(False)
    matplotlib.rcParams["svg.hashsalt"]="moderate-power-blueprint"
    path=ROOT/"bench-section.svg"
    fig.savefig(path,metadata={"Date":None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    export()
