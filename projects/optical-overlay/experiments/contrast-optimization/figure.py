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
    all_scores=read_local("evaluation.csv")
    fig,ax=plt.subplots(1,2,figsize=(11.9,4.9),facecolor="#f7fafc",gridspec_kw={"width_ratios":[1.5,1]})
    fig.subplots_adjust(left=.085,right=.945,top=.72,bottom=.26,wspace=.35)
    fig.text(.085,.92,"Sharpening the moderate-power prototype",fontsize=21,color="#173448",weight="bold")
    fig.text(.085,.845,"Modeled −2 D spherical overlay  ·  38 mm clear aperture  ·  paired 129-point ray traces",
             fontsize=10.5,color="#506580")
    colors={"reoptimized_reference":"#66778a","blueprint":"#ae6634","selected":"#087769"}
    for a in ax:
        a.set_facecolor("#f7fafc")
        a.spines[["top","right"]].set_visible(False)
        a.grid(axis="y",alpha=.24)
        a.set_axisbelow(True)
    for design,label in (("reoptimized_reference","Refitted spectacle lens"),("blueprint","Original blueprint"),("selected","Optimized patch")):
        rows=[r for r in all_scores if r["design"]==design and r["grid"]=="129" and r["subset"]=="fresh"]
        x=[int(r["view"])+1 for r in rows if r["status"]=="ok"]
        y=[float(r["fixed"]) for r in rows if r["status"]=="ok"]
        ax[0].plot(x,y,marker="o",ms=4.,color=colors[design],lw=1.8,label=label)
    ax[0].set(title="Contrast in the 12 comparison views", xlabel="Viewing condition (details in protocol)",
              ylabel="Fixed-receiver contrast score",xticks=list(range(1,13)),ylim=(0,.83))
    ax[0].legend(ncol=3,fontsize=8,frameon=False,loc="upper center",bbox_to_anchor=(.50,-.24))
    ax[1].plot(radii,1000*(corrected-baseline),color=colors["selected"],lw=2.)
    ax[1].fill_between(radii,0,1000*(corrected-baseline),color="#c8e4dc")
    ax[1].set(title="Change to the patch exit surface",xlabel="Radius from the optical axis (mm)",
              ylabel="Axial sag change (µm)",xlim=(0,19))
    ax[1].text(.96,.06,f"Edge thickness {control_thickness[-1]:.3f} → {final_thickness[-1]:.3f} mm",
               ha="right",transform=ax[1].transAxes,fontsize=8,color="#35546d")
    plt.rcParams["svg.hashsalt"]="lens-contrast-optimization"
    graphic=ROOT/"contrast-comparison.svg"
    fig.savefig(graphic,metadata={"Date":None})
    graphic.write_text("\n".join(line.rstrip() for line in graphic.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    main()
