"""Select the first laboratory specimen and measure one-factor tolerances."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np

from prototype import optical, device, form, from_record, read, write, view, vertex_power, WL
from spacing import placed

SCORED_VIEWS = ("far axial","far large pupil","near axial","near small pupil",
                "near 17 deg","far 21 deg","near 24 deg","far 25 deg")
LOSS_LIMIT = .030
STRESS = {
    "nominal": (0.,),
    "decenter_mm": (-.25,-.10,.10,.25),
    "dry_layer_delta_um": (-10.,10.,25.),
    "layer_wedge_edge_um": (-8.,-3.,3.,8.),
    "carrier_front_radius_delta_mm": (-.5,-.25,.25,.5),
    "exit_defocus_error_d": (-.10,-.05,-.025,.025,.05,.10),
    "exit_a4_error_um": (-3.,-1.,1.,3.),
    "vertex_placement_error_mm": (-.5,-.25,.25,.5),
}
STRESS_VIEWS = (("far axial",np.inf,0,5),("near axial",330,0,5),
                ("near 17 deg",400,17,5),("far 25 deg",np.inf,25,5))


def summary():
    data=read("evaluation.csv")+read("spacer_evaluation.csv")
    groups=defaultdict(list)
    for row in data:
        key=tuple(row[k] for k in ("sphere_d","design","diameter_mm","grid"))
        groups[key+(row.get("shift_mm","0.0"),)].append(row)
    results=[]
    for (p,k,diameter,grid,shift), rows in groups.items():
        if k == "reference":
            continue
        control={r["view"]:r for r in groups[p,"reference","38",grid,"0.0"]}
        fitted={r["view"]:r for r in rows}
        scored=[(float(fitted[v]["fixed"]),float(control[v]["fixed"])) for v in SCORED_VIEWS
                if fitted[v]["status"]==control[v]["status"]=="ok"]
        usable=len(scored)==len(SCORED_VIEWS)
        wide_covered=sum(r["status"]=="ok" for r in rows if r["view"] not in SCORED_VIEWS)
        worst=min((a-b for a,b in scored),default=float("-inf"))
        results.append(dict(sphere_d=p,design=k,diameter_mm=diameter,grid=grid,shift_mm=shift,scored=len(scored),
                            stress_views_covered=wide_covered,worst_paired_delta=worst,
                            median_paired_delta=np.median([a-b for a,b in scored]),
                            candidate_median=np.median([a for a,b in scored]),
                            reference_median=np.median([b for a,b in scored]),
                            edge_mm=rows[0]["edge_mm"],passes=usable and worst>=-LOSS_LIMIT))
    write("aperture_summary.csv",results)
    eligible=[r for r in results if r["grid"]=="129" and r["design"]=="silicone"
              and r["scored"]==len(SCORED_VIEWS)]
    # Select a bench specimen. Prefer a passing design, then the lighter correction.
    return max(eligible,key=lambda r:(r["passes"],int(r["sphere_d"]),r["stress_views_covered"],
                                     r["worst_paired_delta"],-float(r["edge_mm"])))



class Wedge:
    """Add an axial ramp to a supported optical surface."""
    def __init__(self, surface, slope):
        self.surface = surface
        self.slope = slope

    def __getattr__(self, key):
        return getattr(self.surface, key)

    def geometry(self, xy):
        z,grad = self.surface.geometry(xy)
        return z + xy[:,0]*self.slope, grad + [self.slope,0.]


def perturb(original, power, diameter, kind, value):
    output=[]
    offset=value if kind=="decenter_mm" else 0.
    for wl,stack in zip(WL,original,strict=True):
        front,rear,entrance,exit = stack
        if kind == "decenter_mm":
            c=rear.cx
            exit = replace(exit,dx=offset,base_c=c)
        if kind == "dry_layer_delta_um":
            entrance=replace(entrance,z=entrance.z+value/1000)
            exit=replace(exit,z=exit.z+value/1000)
        if kind == "layer_wedge_edge_um":
            slope=value/1000/(diameter/2)
            entrance,exit = Wedge(entrance,slope),Wedge(exit,slope)
        if kind == "carrier_front_radius_delta_mm":
            shifted=device(power,"silicone",80+value)
            front,rear = [replace(new,z=old.z) for new,old in zip(shifted.front(wl)[:2],stack[:2],strict=True)]
            point=np.array([[diameter/2,0.]])
            lift=max(0.,(rear.geometry(point)[0]-stack[1].geometry(point)[0]).item())
            entrance,exit=replace(entrance,z=entrance.z+lift),replace(exit,z=exit.z+lift)
        if kind == "exit_defocus_error_d":
            delta=value/(1000*(exit.n1-exit.n0))
            exit=replace(exit,cx=exit.cx+delta,cy=exit.cy+delta)
        if kind == "exit_a4_error_um":
            exit=replace(exit,a4=exit.a4+value/1000)
        surfaces=[front,rear,entrance,exit]
        if kind == "vertex_placement_error_mm":
            surfaces=[replace(s,z=s.z+value) for s in surfaces]
        output.append(surfaces)
    coords=np.vstack((np.zeros((1,2)),diameter/2*np.column_stack(
        (np.cos(np.linspace(0,2*np.pi,257)),np.sin(np.linspace(0,2*np.pi,257))))))
    assert np.diff([s.geometry(coords)[0] for s in output[1]],axis=0).min()>0
    return output,offset


def trial(item):
    p,d,c,spacing,kind,value=item
    nominal=placed(form(device(p,"silicone"),c),p,spacing)
    stack,offset=perturb(nominal,p,d,kind,value)
    power=[vertex_power(stack[1],axis) for axis in (0,1)]
    if kind in ("decenter_mm","layer_wedge_edge_um"):
        power = [None,None]  # Axisymmetric vertex formula is invalid after shift or tilt.
    return [dict(sphere_d=p,diameter_mm=d,mode=kind,value=value,grid=97,
                 view=label,axial_power_x_d=power[0],axial_power_y_d=power[1],
                 **optical(stack,p,view(d0,g,pupil),97,d,offset)) for label,d0,g,pupil in STRESS_VIEWS]


def main():
    selected=summary()
    p=int(selected["sphere_d"])
    frozen=next(r for r in read("frozen.csv") if r["sphere_d"]==str(p) and r["design"]=="silicone")
    _,_,_,coefficient=from_record(frozen)
    d=float(selected["diameter_mm"])
    write("prototype_selection.csv",[selected])
    jobs=[(p,d,coefficient,float(selected["shift_mm"]),k,v) for k,values in STRESS.items() for v in values]
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows=[r for group in pool.map(trial,jobs) for r in group]
    write("tolerance_evaluation.csv",rows)
    baseline={r["view"]:float(r["fixed"]) for r in rows if r["mode"]=="nominal"}
    summary_rows=[]
    for kind,values in STRESS.items():
        for value in values:
            group=[r for r in rows if (r["mode"],r["value"])==(kind,value)]
            losses=[baseline[r["view"]]-float(r["fixed"]) for r in group if r["status"]=="ok"]
            penalty=max(losses,default=None)
            summary_rows.append(dict(mode=kind,value=value,views_scored=len(losses),
                                     worst_contrast_loss=penalty,
                                     passes=len(losses)==len(group) and penalty<=LOSS_LIMIT))
    write("tolerance_summary.csv",summary_rows)


if __name__=="__main__":
    main()
