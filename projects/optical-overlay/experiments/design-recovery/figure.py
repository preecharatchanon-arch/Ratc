"""Plot modeled spacing improvement and bending sensitivity."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from report import ROOT, load

FIGURE = ROOT/"method-comparison.svg"


def main():
    fig, axes = plt.subplots(1,2,figsize=(11,4.7),facecolor="#f7fafc")
    fig.subplots_adjust(left=.1,right=.96,top=.72,bottom=.26,wspace=.38)
    fig.text(.1,.91,"Near focus and shape retention",fontsize=21,weight="bold",color="#193247")
    fig.text(.1,.843,"Matched numerical optics · 38 mm aperture · −1 D cylinder",
             fontsize=10,color="#526981")
    for axis in axes:
        axis.set_facecolor("#f7fafc")
        axis.spines[["top","right"]].set_visible(False)
        axis.grid(axis="y",alpha=.22)
        axis.set_axisbelow(True)
    views = ["near_center","distance_center","near_oblique","distance_wide_check"]
    case_names = ["305 mm\ncenter","Infinity\ncenter","375 mm\n21° gaze","400 mm\n30° gaze"]
    raw = load("vertex_evaluation.csv")
    colors = ("#167767","#4c6284")
    for i,s in enumerate(("-5","-9")):
        selected=[r for r in raw if r["sphere"]==s and r["architecture"]=="0" and r["grid"]=="97"]
        result={(r["view"], r["shift_mm"]=="0.0"):float(r["fixed"]) for r in selected}
        axes[0].bar(np.arange(4)+(.19 if i else -.19),
                    [result[x,False]-result[x,True] for x in views],width=.34,color=colors[i],
                    label=f"−{abs(int(s))} D full patch")
    axes[0].set(title="Change after moving and recalibrating",xticks=range(4),xticklabels=case_names,
                ylabel="Change in fixed-receiver contrast score",ylim=(-.079,.295))
    axes[0].axhline(0,color="#6c8496",lw=.9)
    axes[0].legend(frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.50,-.29),fontsize=8)
    bend=load("bend_summary.csv")
    methods = ("equal_curvature","equal_sag")
    groups = (("-5","0"),("-5","2"),("-9","0"),("-9","2"))
    for i, method in enumerate(methods):
        values=[max(float(r["largest_paired_loss"]) for r in bend if
                    (r["sphere"],r["architecture"],r["grid"],r["method"])==(s,a,"129",method)
                    and r["radius_shift_mm"]!="0") for s,a in groups]
        axes[1].bar(np.arange(4)+(.19 if i else -.19),values,width=.34,
                    color=("#56789e","#a96540")[i],
                    label=("Equal curvature change","Equal axial sag change")[i])
    axes[1].axhline(.020,lw=1,color="#6c8496",linestyle=":")
    axes[1].text(3.48,.0217,"0.020 screen",ha="right",fontsize=8,color="#465f74")
    axes[1].set(title="Worst loss across two carrier mismatches",xticks=range(4),
                xticklabels=["−5 D\nfull","−5 D\nsplit","−9 D\nfull","−9 D\nsplit"],
                ylabel="Largest paired contrast loss",ylim=(0,.069))
    axes[1].legend(frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.50,-.29),fontsize=8)
    plt.rcParams["svg.hashsalt"]="optical-overlay-recovery"
    fig.savefig(FIGURE,metadata={"Date":None})
    FIGURE.write_text("\n".join(line.rstrip() for line in FIGURE.read_text().splitlines())+"\n")


if __name__=="__main__":
    main()
