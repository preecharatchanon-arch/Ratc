"""Summarize traced method controls without cherry-picking viewing conditions."""
from collections import defaultdict
import csv
from statistics import median

from recovery import ROOT, write
from analyze import read


def load(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def focus_summary(rows):
    groups = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ("sphere","architecture","grid","power_offset_d","a4_change_um"))
        groups[key][r["view"]] = float(r["fixed"]) if r["status"] == "ok" else None
    result = []
    for (p,a,g,x,q), views in groups.items():
        if any(s is None for s in views.values()):
            continue
        base = groups[(p,a,g,"0.0","0.0")]
        deltas = {name: value-base[name] for name,value in views.items()}
        worst_other = min(deltas.values())
        result.append(dict(sphere=p, architecture=a, grid=g, power_offset_d=x, a4_change_um=q,
                           centered_near_delta=deltas["near_center"],
                           near_large_delta=deltas["near_large_pupil"],
                           distance_center_delta=deltas["distance_center"],
                           distance_large_delta=deltas["distance_large_pupil"],
                           median_delta=median(deltas.values()), worst_delta=worst_other,
                           worst_view=min(deltas,key=deltas.get),
                           passes=deltas["near_center"]>=.05 and worst_other>=-.02))
    return result


def bend_summary(rows):
    groups = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ("sphere","architecture","grid","method","radius_shift_mm"))
        groups[key][r["view"]] = r
    result = []
    for (p,a,g,m,d), views in groups.items():
        matched = groups[(p,a,g,m,"0")]
        assert set(matched)==set(views)
        deltas = [float(matched[v]["fixed"])-float(r["fixed"]) for v,r in views.items()
                  if matched[v]["status"]==r["status"]=="ok"]
        representative = next(iter(views.values()))
        result.append(dict(sphere=p, architecture=a, grid=g, method=m, radius_shift_mm=d,
                           compared=len(deltas), largest_paired_loss=max(deltas,default=None),
                           max_thickness_change_um=float(representative["max_thickness_change_um"]),
                           max_power_error_d=float(representative["max_power_error_d"])))
    return result


def shared_focus():
    """Apply the numerical spectacle reference's peak to every device at that view."""
    groups = defaultdict(dict)
    for r in read("near_focus.csv.gz"):
        key = tuple(r[k] for k in ("sphere_d","distance_mm","gaze_deg","azimuth_deg","pupil_mm"))
        groups[key].setdefault(r["design"], {})[float(r["added_curvature_d"])] = float(r["score"])
    output = []
    for key, devices in groups.items():
        ref = next(vals for name,vals in devices.items() if name.startswith("Modeled meniscus"))
        offset = max(ref,key=ref.get)
        for name, scores in devices.items():
            own = max(scores,key=scores.get)
            output.append(dict(zip(("sphere_d","distance_mm","gaze_deg","azimuth_deg","pupil_mm"),key),
                               design=name, receiver_zero=scores[0.], reference_offset_d=offset,
                               score_common_reference_focus=scores[offset], own_peak_offset_d=own,
                               own_peak=scores[own], delta_at_common_ref_focus=scores[offset]-ref[offset]))
    return output


def grid_check(rows, keys, score="fixed", status="status"):
    by_view = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in keys)
        assert r["grid"] not in by_view[key]
        by_view[key][r["grid"]] = r
    deltas = []
    for pair in by_view.values():
        if len(pair) == 2:
            a, b = pair.values()
            assert a[status] == b[status]
            if a[status] == "ok":
                deltas.append(abs(float(a[score])-float(b[score])))
    assert deltas and max(deltas) < .003
    return len(deltas),max(deltas)


def main():
    focus_rows = load("focus.csv")
    bend_rows = load("bend.csv")
    focus = focus_summary(focus_rows)
    bend = bend_summary(bend_rows)
    focus_count, focus_diff = grid_check(focus_rows,("sphere","architecture","power_offset_d","a4_change_um","view"))
    bend_count, bend_diff = grid_check(bend_rows,("sphere","architecture","radius_shift_mm","method","view"))
    refit_count, refit_diff = grid_check(load("refit_evaluation.csv"),
                                        ("sphere","architecture","view"),"trial_score","trial_status")
    write("grid-checks.csv", [dict(check=label, paired_cases=count, max_score_delta=error)
                            for label,count,error in (("optical_offset",focus_count,focus_diff),
                                                      ("bending",bend_count,bend_diff),
                                                      ("spacing_and_refit",refit_count,refit_diff))])
    write("focus_summary.csv", focus)
    write("bend_summary.csv", bend)
    write("shared_focus.csv", shared_focus())


if __name__ == "__main__":
    main()
