"""Check frozen data, convergence and the exported optical geometry."""
from collections import Counter
import numpy as np

from prototype import read, write, device, form, from_record, vertex_power, PUPIL_Z
from spacing import placed


def compare_grids(name, expected):
    data=read(name)
    labels=("sphere_d","design","diameter_mm","view")
    lower={tuple(r[k] for k in labels):r for r in data if r["grid"]=="97"}
    higher={tuple(r[k] for k in labels):r for r in data if r["grid"]=="129"}
    assert len(lower)==len(higher)==expected and lower.keys()==higher.keys()
    assert all(lower[k]["status"]==higher[k]["status"] for k in lower)
    scored=[k for k in lower if lower[k]["status"]=="ok"]
    delta=max(abs(float(lower[k]["fixed"])-float(higher[k]["fixed"])) for k in scored)
    assert delta<.002
    return dict(file=name,paired_views=expected,scored_pairs=len(scored),max_score_difference=delta)


def main():
    result=[compare_grids(name,n) for name,n in (("evaluation.csv",140),("spacer_evaluation.csv",120))]
    selected=read("prototype_selection.csv")[0]
    spec=next(r for r in read("frozen.csv") if (r["sphere_d"],r["design"]) ==
                                             (selected["sphere_d"],selected["design"]))
    p,k,radius,coeff=from_record(spec)
    shift=float(selected["shift_mm"])
    model=placed(form(device(p,k,radius),coeff),p,shift)[1]
    axial=[vertex_power(model,i) for i in (0,1)]
    target=next(r for r in read("spacer_selection.csv") if r["sphere_d"]==str(p) and r["design"]==k)
    assert np.allclose(axial,float(target["assembly_vertex_d"]),rtol=0,atol=1e-10)
    assert np.isclose(PUPIL_Z-model[-1].z,17.92077891768421,rtol=0,atol=1e-10)
    profile=read("radial-profile.csv")
    names=("carrier_front","carrier_rear","patch_contact","patch_exit")
    for surface,name in zip(model,names,strict=True):
        xy=np.column_stack(([float(r["radius_mm"]) for r in profile],np.zeros(len(profile))))
        height=surface.geometry(xy)[0]-shift
        assert np.max(abs(height-[float(r[name+"_z_mm"]) for r in profile]))<1e-10
    bounds=Counter((r["width_scale"],r["passes"]) for r in read("corner_summary.csv"))
    assert sum(bounds.values())==32 and bounds["0.5","True"]==16 and bounds["1.0","True"]==9
    print("Verified the dimensional export and 32 combined tolerance corners.")
    write("grid-checks.csv",result)


if __name__=="__main__":
    main()
