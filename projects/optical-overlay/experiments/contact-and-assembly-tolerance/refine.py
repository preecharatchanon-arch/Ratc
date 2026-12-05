"""Diagnose compounds and test a narrower budget on previously unused viewing cells."""
import csv
from statistics import median
from collections import defaultdict
from followup import NEW
from sensitivity import ROOT, run_tasks, save, compare

FRESH=[(310,0,115,5),(410,17,100,5),(580,27,163,6),(float("inf"),32,80,5)]


def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def maximum(rows):
    return max(r["loss"] if r["loss"] is not None else 1. for r in rows)


def main():
    scenarios={r["case"]:{k:float(v) for k,v in r.items() if k!="case"}
               for r in read("joint_settings.csv") if r["case"].startswith("1_")}
    groups=defaultdict(list)
    for row in read("joint.csv"):
        if row["n"]=="65" and row["mode"] in scenarios:
            groups[row["mode"]].append(float(row["loss"] or 1.))
    worst=sorted(groups,key=lambda k:max(groups[k]),reverse=True)[:3]
    params=list(scenarios[worst[0]])
    tasks=[("nominal",{},97,NEW)]
    for case in worst:
        settings=scenarios[case]
        tasks.append((case,settings,97,NEW))
        tasks.extend((f"{case}/{k}",dict(settings,**{k:0.}),97,NEW) for k in params)
    raw=run_tasks(tasks)
    data={r[0]["mode"]:compare(r,raw[0]) for r in raw[1:]}
    rows=[dict(parameter=k,case=case,loss_full=maximum(data[case]),
               loss_removed=maximum(data[f"{case}/{k}"]),
               recovered=maximum(data[case])-maximum(data[f"{case}/{k}"]))
          for k in params for case in worst]
    save("joint_ablation.csv",rows)
    ranking=sorted(params,key=lambda k:median(r["recovered"] for r in rows if r["parameter"]==k),reverse=True)
    print("Ablation ranking",[(k,median(r["recovered"] for r in rows if r["parameter"]==k)) for k in ranking],flush=True)
    candidate=[("targeted",dict.fromkeys(params,1.)|dict.fromkeys(ranking[:2],.5)),
               ("uniform_040",dict.fromkeys(params,.4))]
    matrix=[(f"{name}/{case}",{k:v*mult[k] for k,v in spec.items()})
            for name,mult in candidate for case,spec in scenarios.items()]
    baselines=run_tasks([("nominal",{},n,FRESH) for n in (65,97)])
    sweep=[compare(g,baselines[0]) for g in run_tasks([(name,v,65,FRESH) for name,v in matrix])]
    peaks=[max(range(i,i+16),key=lambda j:maximum(sweep[j])) for i in (0,16)]
    repeats=set(peaks)
    repeats.update(i for i,g in enumerate(sweep) if abs(maximum(g)-.02)<=.003)
    refined=sweep.copy()
    extra=[]
    for i,g in zip(sorted(repeats),run_tasks([(matrix[i][0],matrix[i][1],97,FRESH) for i in sorted(repeats)])):
        refined[i]=compare(g,baselines[1])
        extra.extend(refined[i])
    save("revised_joint.csv",[r for g in sweep for r in g]+extra)
    save("revised_joint_settings.csv",[dict(mode=key,**value) for key,value in matrix])
    outcomes=[]
    for i,(name,_) in zip((0,16),candidate):
        blocks=refined[i:i+16]
        result=dict(candidate=name,passed=sum(maximum(g)<=.02 for g in blocks),
                    total=len(blocks),worst_loss=max(maximum(g) for g in blocks))
        outcomes.append(result)
        print(result,flush=True)
    save("revised_joint_decision.csv",outcomes)


if __name__=="__main__":
    main()
