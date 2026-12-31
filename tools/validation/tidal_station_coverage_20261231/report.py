"""Compare direct section values with the mean of the containing channel.

This is a geometry and clock audit, with no observations or skill estimate.
"""
from dataclasses import replace
import json
import math
from pathlib import Path
import sys

from fdmr_runner import ledger, tidal_scores as ts
from map_stations import MODELS


def examine(region, run):
    pub=run/"latest"
    entry=json.loads((pub/"reach.json").read_bytes())
    gauges=ts.gauges_for(region)
    start=ledger.stamp(entry["now"])
    issue=start+3667
    direct=ts.predictions(pub,entry,gauges,issue)
    mean=ts.predictions(pub,entry,[replace(g,section=None,datum=None) for g in gauges],issue)
    expected=list(range((issue//900+1)*900,issue+14*86400+1,900))
    summary={}
    for g in gauges:
        x=direct[g.site]
        y=mean[g.site]
        assert [t for t,v in x]==[t for t,v in y]==expected and len(expected)==1344
        diffs=[100*(s-m) for (_,s),(_,m) in zip(x,y,strict=True)]
        assert all(math.isfinite(v) for v in diffs)
        summary[g.site]=dict(role=g.role,channel=g.channel,section=g.section,count=len(x),
                             rms_cm=round(math.sqrt(math.fsum(d*d for d in diffs)/len(diffs)),5),
                             max_cm=round(max(map(abs,diffs)),5))
    control=json.loads((run/"summary.json").read_bytes())
    assert all(v["changed"]==0 for v in control["fields"].values())
    return dict(start=start,cutoff=issue,first=expected[0],last=expected[-1],stations=summary,
                unchanged=sum(v["n"] for v in control["fields"].values()))


if __name__=="__main__":
    base=Path(sys.argv[1])
    report={m:examine(Path("regions")/m,base/m) for m in MODELS}
    for m,r in report.items():
        metrics=[s["rms_cm"] for s in r["stations"].values()]
        print(m,len(metrics),r["unchanged"],min(metrics),max(metrics))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(report,f,indent=2,sort_keys=True,allow_nan=False)
        f.write("\n")
