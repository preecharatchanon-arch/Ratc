"""Stress the selected geometry with simultaneous signed perturbations."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from prototype import read, write, from_record, form, device, optical, view
from spacing import placed
from acceptance import perturb, STRESS_VIEWS, LOSS_LIMIT

# Narrow-screen hypotheses. A half-width trial checks a fallback bench target.
LEVELS = (
    ("carrier_front_radius_delta_mm", .10),
    ("exit_defocus_error_d", .010),
    ("exit_a4_error_um", .40),
    ("vertex_placement_error_mm", .25),
)


def run(job):
    signs, scale, selected, frozen = job
    sphere,kind,radius,coeff=from_record(frozen)
    diameter=float(selected["diameter_mm"])
    nominal=placed(form(device(sphere,kind,radius),coeff),sphere,float(selected["shift_mm"]))
    stack=nominal
    adjustments = {k:s*d*scale for (k,d),s in zip(LEVELS,signs,strict=True)}
    for k,v in adjustments.items():
        stack,_=perturb(stack,sphere,diameter,k,v)
    for label,d,g,p in STRESS_VIEWS:
        outcome=optical(stack,sphere,view(d,g,p),97,diameter)
        yield dict(width_scale=scale, signs="/".join(str(x) for x in signs),view=label,
                   **adjustments,**outcome)


def task(job):
    return list(run(job))


def main():
    selected=read("prototype_selection.csv")[0]
    design=next(r for r in read("frozen.csv") if r["design"]==selected["design"]
                and r["sphere_d"]==selected["sphere_d"])
    base={r["view"]:float(r["fixed"]) for r in read("tolerance_evaluation.csv") if r["mode"]=="nominal"}
    work=[((0,0,0,0),0.,selected,design)]
    work.extend((signs,scale,selected,design)
                for signs,scale in product(product((-1,1),repeat=4),(.5,1.)))
    with ProcessPoolExecutor(max_workers=5) as pool:
        groups=list(pool.map(task,work))
    assert max(abs(float(r["fixed"])-base[r["view"]]) for r in groups[0]) < 1e-11
    summary=[]
    for group in groups[1:]:
        loss=max((base[r["view"]]-r["fixed"] if r["status"]=="ok" else 1.) for r in group)
        summary.append(dict(width_scale=group[0]["width_scale"],signs=group[0]["signs"],
                            worst_loss=loss,passes=loss<=LOSS_LIMIT))
    write("corner_evaluation.csv",[r for rows in groups for r in rows])
    write("corner_summary.csv",summary)


if __name__=="__main__":
    main()
