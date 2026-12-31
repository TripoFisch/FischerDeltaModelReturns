"""Evaluate all six exploratory branches at both locations on matched HBP hours."""
import argparse
from pathlib import Path

import numpy as np

from inlet import BANDS, BRANCHES, CASES, HERE, WEIGHTS, check, read, save, sha
from archived_gauge import measured
from compare import combine, paired


def describe(data):
    """Make the old comparison routine's labels explicit for a new pairing."""
    if type(data) is list:
        return [describe(v) for v in data]
    if type(data) is not dict:
        return data
    return {{"channels":"control","pool":"candidate"}.get(k,k):describe(v) for k,v in data.items()}


def evaluate(base,sensors,branches,dest):
    proof=read(branches/"proof.json")
    check(proof["controls"]==sha(base/"sealed.json") and set(CASES)==set(proof["products"]),
          "wrong cohort")
    original=HERE.parent/"canal_banks_seasons_20261231"/"comparison.json"
    check(read(sensors/"sources.json")==read(original)["sources"],"changed observations")
    pairs={}
    for key,times,obs,_ in measured(base,sensors):
        row=proof["products"][key]
        check(row["code"]==sha(HERE/"inlet.py") and row["operator"]==sha(HERE/"turnover.py")
              and row["sha256"]==sha(branches/(key+".npz")),"changed estimates")
        with (np.load(base/(key+".npz"),allow_pickle=False) as prior,
              np.load(branches/(key+".npz"),allow_pickle=False) as models):
            np.testing.assert_array_equal(times,prior["hourly"])
            for field in BANDS:
                for seg in (6,7):
                    for label in BRANCHES:
                        for w in WEIGHTS:
                            alt=label+"_"+w
                            prefix=f"s{seg}_{field}_"
                            candidate=models[prefix+alt]
                            for opponent in ("channels","pool"):
                                group=(alt,opponent,seg,field)
                                inputs=dict(channels=prior[prefix+opponent],pool=candidate)
                                summary,residual=paired(obs[field],inputs,field)
                                summary.pop("days")
                                summary.pop("no_spikes")
                                pairs.setdefault(group,{})[key]=(summary,residual)
    result={}
    for (arm,opponent,seg,field),groups in pairs.items():
        stats={d:s for d,(s,_) in groups.items()}
        combined=combine(stats,{d:e for d,(_,e) in groups.items()})
        group=result.setdefault(arm,{}).setdefault(opponent,{})
        group[f"s{seg}_{field}"]=describe(dict(starts=stats,summary=combined))
    for arm,rows in result.items():
        for rival,metrics in rows.items():
            statuses=[v["summary"]["passes"] for v in metrics.values()]
            metrics["passes_all"]=all(statuses) if None not in statuses else None
            print(arm,rival,metrics["passes_all"],[(k,
                v["summary"]["eligible_scores"]["candidate"].get("rms"),
                v["summary"]["starts_won"]) for k,v in metrics.items() if k.startswith("s6_")])
    save(dest,dict(scorer=sha(Path(__file__)),origin=sha(original),seal=sha(branches/"proof.json"),
                   results=result))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("base","sensors","branches","dest"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    evaluate(args.base,args.sensors,args.branches,args.dest)
