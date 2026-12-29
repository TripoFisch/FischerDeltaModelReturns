"""Match all six clocks. Unchanged dates must follow from the policy, never from score."""
from unittest.mock import patch
import sys
import numpy as np
import gate_scores as gs
import tp_switch as ts
from node_recheck import read,trace,verified_load
from marsh import HERE,CASES,save,sha
from node197_geometry import normalize


def assignment(c,a):
    if a in ("intfull","inthalf"):
        meta=read("tp-intake-pressure.json")[c]
        if not meta["admitted"]:return "nbase","no pre-issue pressure trigger"
        assert trace(c,a)["intake"]["admitted"]
    elif a in ("dnodes","dlower","dfraction","dcommon"):
        fixed=read("tp-demand-fixed.json")[c]
        if fixed["trials"][a]["exact"]:
            assert fixed["reference"]==sha(ts.path(c,"nbase"))
            return "nbase","all applied commands identical by induction"
        assert trace(c,a)["demand"]["reproduced"]
    elif a in ("bdirect","btrough","bwide","bfriction"):
        assert trace(c,a)["resection"]["valid"]
    else:raise ValueError(a)
    return a,"replayed"


def benchmark(name,arms):
    aliases={}
    records={}
    for c in CASES:
        aliases[c]={}
        records[c]={}
        for a in arms:
            key,why=assignment(c,a)
            aliases[c][a]=key
            r=trace(c,key)
            records[c][a]=dict(arm=key,reason=why,forecast=r["forecast"],
                           applied=r["operations"],source=sha(HERE/(c+"-"+key+"-trace.json")))
    with (patch.dict(gs.ALIASES,aliases),patch.object(gs.pair,"get",gs.get),
          patch.object(gs.ts,"get",gs.get),patch.object(gs.ts,"TARGET",gs.pair.TARGET),
          patch.object(gs.old,"save",save),patch.object(gs.old,"HERE",HERE),
          patch.object(np,"load",verified_load)):
        table,checks,matched=gs.summarize(arms,name)
    assert table["all"]["pairs"]==233 and abs(table["all"]["prior"]["rmse"]-433.9251806554227)<1.e-8
    allsites=read(name+"-regional.json")
    uniform={}
    for band in gs.ts.BANDS:
        rows=[r for c,k,r in gs.ts.pairs(allsites,band) if k==ts.ci.TP]
        uniform[band]=gs.summary(rows,arms)
    decision={}
    for a in arms:
        matched_guard={}
        for tag in ("whole","five"):
            baseline=matched[tag]["prior"]
            test=matched[tag][a]
            assert test["wins"]+test["losses"]==21
            matched_guard[tag]=dict(wins=test["wins"]>=baseline["wins"],
                    error=test["mean_rmse"][a]<=baseline["mean_rmse"]["prior"]+1e-8)
        row=checks[a]["bands"]["whole-all"]
        gate=decision[a]=dict(salt=checks[a]["safe"],water=checks[a]["safe_water"],
             competitor=matched_guard,raw_hold=row["new"],old_hold=row["control"],
             regional=table["all"][a]["rmse"]<=table["all"]["prior"]["rmse"]+1.e-8,
             local=uniform["whole"][a]["rmse"]<uniform["whole"]["prior"]["rmse"])
        print(a,table["all"][a]["rmse"],uniform["whole"][a]["rmse"],row["new"],gate)
    save(name+"-benchmark.json",normalize(dict(sources=records,summary=table,local=uniform,
         decisions=decision,comparison=matched)))


if __name__=="__main__":benchmark(sys.argv[1],sys.argv[2:])
