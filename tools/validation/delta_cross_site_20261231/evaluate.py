"""Score only first valid matched observations from previously sealed predictions."""
from collections import Counter
from pathlib import Path
import argparse

import numpy as np

from paired_issue import PREDICT, locked
from network_stations import END, GROUPS, HOUR, SITES, START, require, save, sha, snapshot

LEADS=((1,24),(25,120),(121,168),(169,336))


def score(error):
    if not len(error):
        return dict(samples=0)
    return dict(samples=len(error),bias=float(np.mean(error)),rms=float(np.sqrt(np.mean(error**2))),
                median_absolute_error=float(np.median(abs(error))))


def verdict(candidate,other):
    if abs(candidate-other)<=.05*other:
        return "tie"
    return "win" if candidate<other else "loss"


def paired(obs,arms,chosen,elapsed):
    common=np.isfinite(obs)
    for key in chosen:
        common&=np.isfinite(arms[key])
    error={k:arms[k]-obs for k in chosen}
    n=int(np.sum(common.reshape(-1,4).any(axis=1)))
    def block(a,b):
        idx=slice(4*(a-1),4*b)
        keep=common[idx]
        return {k:score(e[idx][keep]) for k,e in error.items()}
    return dict(hours=n,readings=int(common.sum()),complete=elapsed and n>=269,
                scores=block(1,336),days=[block(j*24+1,(j+1)*24) for j in range(14)],
                leads={f"{a}-{b}":block(a,b) for a,b in LEADS})


def ledger(folder,proof):
    require(sha(folder/"initial"/"sources.json")==proof["observations"],"initial archive changed")
    windows=[]
    for file in sorted(folder.glob("*/sources.json")):
        info,sites,invalid=snapshot(file.parent)
        if info["prior"]:
            require(file.parent.name=="initial","multiple initializations")
            continue
        windows.append((info["saved_at"],file,sites,invalid))
    require(len({r[0] for r in windows})==len(windows),"ambiguous acquisition order")
    used={k:{} for k in SITES}
    bad={k:set() for k in SITES}
    latest={k:{} for k in SITES}
    changes=[]
    records=[]
    last=0
    for at,file,sites,invalid in sorted(windows):
        for k in SITES:
            bad[k].update(invalid[k])
            for t,(v,acquired) in sites[k].items():
                require(START<t<=min(acquired,END) and acquired<=at,"invalid observed date")
                prior=latest[k].get(t)
                if t not in used[k]:
                    used[k][t]=dict(value=v,acquired=acquired,captured=at)
                elif prior!=v:
                    changes.append(dict(site=k,time=t,old=prior,new=v,captured=at))
                latest[k][t]=v
        records.append(dict(tag=file.parent.name,saved=at,digest=sha(file)))
        last=at
    return dict(initial=used,changes=changes,invalid={k:sorted(v) for k,v in bad.items()},
                receipts=records,latest=last)


def compare_sites(data,observations):
    last=observations["latest"]
    complete=last>=END
    checks={}
    for key,values in data["sites"].items():
        series=observations["initial"][key]
        obs=np.array([series.get(int(t),{}).get("value",np.nan) for t in PREDICT])
        models={k:np.asarray(v,float) for k,v in values.items()}
        require(all(v.shape==obs.shape for v in models.values()),"inconsistent clocks")
        groups={"native":("model","reference")}
        if "persistence" in models:
            groups["simple"]=("model","reference","persistence")
        if "local" in models and "persistence" in models:
            groups["local"]=("local","model","reference","persistence","mean")
        if "directed" in models:
            groups["transfer"]=("directed","geographic","model","reference")
            if "mean" in models and "persistence" in models:
                groups["complete"]=("directed","geographic","model","reference","persistence","mean")
        checks[key]={label:paired(obs,models,arms,complete) for label,arms in groups.items()}
    return checks


def aggregate(data,checks):
    groups={}
    for group in ("absent","reserved","other"):
        group_keys=[k for k in SITES if GROUPS[k]==group]
        summaries={}
        for label,chosen in (("native","model"),("simple","model"),("local","local"),
                             ("transfer","directed"),("complete","directed")):
            rows={k:checks[k][label] for k in group_keys if k in checks and label in checks[k]}
            valid={k:r["scores"] for k,r in rows.items() if r["complete"]}
            channels={data["locations"][k]["channel"] for k in valid}
            opponents={}
            if valid:
                for other in next(iter(valid.values())):
                    if other==chosen:
                        continue
                    pairs=[(v[chosen]["rms"],v[other]["rms"]) for v in valid.values()]
                    counts=Counter(verdict(a,b) for a,b in pairs)
                    medians=np.median(pairs,axis=0)
                    opponents[other]=dict(wins=counts["win"],ties=counts["tie"],losses=counts["loss"],
                        candidate_median=float(medians[0]),other_median=float(medians[1]))
            decision=None
            if group=="absent" and label=="complete" and len(channels)>=5:
                decision=all(opponents[k]["wins"]>len(valid)/2 and
                             opponents[k]["candidate_median"]<opponents[k]["other_median"]
                             for k in ("model","geographic"))
                decision=decision and all(opponents[k]["losses"]<=len(valid)/2
                                          for k in ("persistence","reference"))
            summaries[label]=dict(population=len(group_keys),eligible_models=len(rows),
                 scored_sites=sorted(valid),channels=len(channels),opponents=opponents,
                 passes=decision)
        groups[group]=summaries
    return groups


def publish(out,snapshots,destination):
    data,proof=locked(out)
    log=ledger(snapshots,proof)
    results=compare_sites(data,log)
    groups=aggregate(data,results)
    destination.mkdir(mode=0o700,exist_ok=False)
    save(destination/"measurements.json",log)
    save(destination/"scores.json",dict(issue=proof["file"],receipts=log["receipts"],
              latest=log["latest"],horizon_elapsed=log["latest"]>=START+336*HOUR,
              revisions=len(log["changes"]),groups=groups,sites=results))
    for name,summary in groups.items():
        matched=[k for k,v in results.items() if GROUPS[k]==name and v["native"]["hours"]>0]
        print(name,"observed",len(matched),"complete",len(summary["native"]["scored_sites"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("out","snapshots","destination"):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    publish(a.out,a.snapshots,a.destination)
