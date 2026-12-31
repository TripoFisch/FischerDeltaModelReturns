"""Score both HBP locations and expose every start and both seasons."""
import argparse
from pathlib import Path

import numpy as np

from archived_gauge import measured
from seasonal import CASES, sha, read
from compare_pumps import LIMITS, metric, spike_flags
from measurements import check, save
from pump_archive import BANDS

ARMS=("channels","pool")
SUMMER=("aug19","sep03")


def paired(values,forecasts,field):
    common=np.isfinite(values)&np.isfinite(forecasts["channels"])&np.isfinite(forecasts["pool"])
    spikes=spike_flags(values,LIMITS[field][-1])
    error={k:forecasts[k]-values for k in ARMS}
    def compare(mask):
        return {k:metric(e[mask]) for k,e in error.items()}
    days=[]
    for j in range(0,len(values),24):
        subset=common&(np.arange(len(values))//24==j//24)
        days.append(compare(subset))
    supported=[v for v in days if v["channels"]["samples"]>=18]
    wins=sum(row["pool"]["rms"]<row["channels"]["rms"] for row in supported)
    n=int(common.sum())
    whole=compare(common)
    result=dict(all_hours=whole,no_spikes=compare(common&~spikes),spikes=int((spikes&common).sum()),
                days=days,block_wins=wins,blocks=len(supported),
                expected=len(values),paired=n,eligible=n>=.80*len(values),
                wins=(whole["pool"]["rms"]<whole["channels"]["rms"]) if n else None)
    return result,{k:v[common] for k,v in error.items()}


def combine(by_date,traces):
    keys=[k for k in CASES if by_date[k]["eligible"]]
    def score(cases):
        return {a:metric(np.concatenate([traces[d][a] for d in cases]) if cases else np.array([]))
                for a in ARMS}
    totals=score(keys)
    summer=score([k for k in keys if k in SUMMER])
    fall=score([k for k in keys if k not in SUMMER])
    wins=sum(by_date[k]["wins"] for k in keys)
    blocks=sum(by_date[k]["blocks"] for k in keys)
    good=sum(by_date[k]["block_wins"] for k in keys)
    supported=(len(keys)>=4 and min(summer["pool"]["samples"],fall["pool"]["samples"])>0)
    # Apply the two seasonal tests independently of the combined comparison.
    sign=(all(x["pool"]["rms"]<x["channels"]["rms"] for x in (totals,summer,fall)) and
          abs(totals["pool"]["bias"])<abs(totals["channels"]["bias"]) and
          wins>len(keys)/2 and good>blocks/2) if supported else None
    return dict(eligible=keys,starts_won=wins,blocks_won=good,blocks=blocks,
                eligible_scores=totals,all_starts=score(CASES),
                summer=summer,fall=fall,passes=sign)


def report(base,archive,destination):
    counts={}
    pairs={}
    errors={}
    for key,times,values,log in measured(base,archive):
        counts[key]=log
        with np.load(base/(key+".npz"),allow_pickle=False) as rows:
            np.testing.assert_array_equal(rows["hourly"],times)
            for segment in (6,7):
                for field in BANDS:
                    forecasts={a:rows[f"s{segment}_{field}_{a}"] for a in ARMS}
                    check(all(v.shape==times.shape for v in forecasts.values()),"shape mismatch")
                    summary,residual=paired(values[field],forecasts,field)
                    name=f"s{segment}_{field}"
                    pairs.setdefault(name,{})[key]=summary
                    errors.setdefault(name,{})[key]=residual
    aggregate={k:combine(v,errors[k]) for k,v in pairs.items()}
    check(len(aggregate)==4,"missing sensitivity")
    labels=[v["passes"] for v in aggregate.values()]
    for k,v in aggregate.items():
        print(k,v["eligible_scores"],v["starts_won"],v["blocks_won"],v["blocks"],v["passes"])
    save(destination,dict(sources=read(archive/"sources.json"),program=sha(Path(__file__)),
         counts=counts,results=pairs,aggregate=aggregate,all_pass=all(labels) if None not in labels else None))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("sealed_run","sources","new_report"):
        p.add_argument(name,type=Path)
    opts=p.parse_args()
    report(opts.sealed_run,opts.sources,opts.new_report)
