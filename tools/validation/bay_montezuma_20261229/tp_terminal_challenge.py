"""Recheck the terminal contact case on the nominal and independently doubled clocks."""
import json,sys
from unittest.mock import patch
import numpy as np

import tp_disjoint as flow
import tp_terminal as terminal
import tp_matched as matched
import tp_operator as op
import gate_scores as gate
from marsh import HERE,MC,CASES,save,sha,clock
from node197_geometry import normalize

LOW="mshort"
HIGH="mhalf"
REF="mzero"
TEST="msplit"
FINE=("mzeroh","msplith")


class Extent(flow.Capture):
    def __init__(self,c,a):
        assert a in (LOW,HIGH)
        super().__init__(c,TEST)
        dx,x=op.projections()
        self.r=x["platform"]/dx if a==LOW else .5


def audit(c,arms):
    t,obs,hold,source=terminal.observations(c)
    labels=[*op.projections()[1],"first_cell","junction"]
    data={}
    proof={}
    clock_ref=None
    for a in arms:
        r,b,d=matched.record(c,a)
        np.testing.assert_array_equal(r["t"],t)
        assert b["names"]==labels
        f=HERE/(c+"-"+a+"-allocation.json")
        log=json.loads(f.read_bytes())
        assert log["new"]==d and log["divisor"]==(2 if a in FINE else 1)
        assert log["spin"]["ratio"]<1.e-6 and log["issued"]["ratio"]<1.e-6
        if clock_ref is None:clock_ref=(log["calendar"],b["history"],log["calls"]/log["divisor"])
        assert clock_ref==(log["calendar"],b["history"],log["calls"]/log["divisor"])
        if a not in (REF,FINE[0]):
            assert log["same_clock"]==proof[FINE[0] if a in FINE else REF]["trace"]
        proof[a]=dict(trace=d,allocation=sha(f),calls=log["calls"],area=log["area"])
        data[a]=r
    pairs=[(REF,a) for a in arms if a not in (REF,*FINE)]
    if FINE[0] in arms:
        pairs.extend([(FINE[0],FINE[1]),(REF,FINE[0]),(TEST,FINE[1])])
    detail={}
    for b,a in pairs:
        tag=a+"-vs-"+b
        section=detail[tag]={}
        for i,k in enumerate(labels):
            section[k]=terminal.paired(t,obs,data[b]["p"][:,i],data[a]["p"][:,i],hold)
    with np.load(op.PRIOR/(c+"-observed.npz")) as raw:
        names=raw["names"].tolist()
        np.testing.assert_array_equal(raw["t"],t)
        y=raw["actual"]
        initial=raw["hold"]
    hours=(t-clock(c)[0])/3600.
    regional={}
    for key,(lo,hi) in op.WINDOWS.items():
        band=regional[key]={}
        for i,k in enumerate(names):
            ok=(hours>lo)&(hours<=hi)&np.isfinite(y[:,i])
            if ok.sum()<24:continue
            row=band[k]={a:op.rmse(r["y"][ok,i]-y[ok,i]) for a,r in data.items()}
            if np.isfinite(initial[i]):row["hold"]=op.rmse(initial[i]-y[ok,i])
    return dict(controls=source,files=proof,positions=detail,regional=regional,comparisons=pairs)


def review(group,arms):
    rows={c:audit(c,arms) for c in CASES}
    public={}
    dates=list(rows)
    primary=[c for c in dates if c!="nov19"]
    assert len(primary)==5
    for b,a in rows[dates[0]]["comparisons"]:
        tag=a+"-vs-"+b
        item=public[tag]={}
        region=[v for c in dates for v in rows[c]["regional"]["whole"].values()]
        item["regional"]=dict(n=len(region),means={k:np.mean([v[k] for v in region]) for k in (b,a)},
               better=sum(v[a]<v[b] for v in region),
               matched=sum("hold" in v for v in region),
               held={k:sum("hold" in v and v[k]<v["hold"] for v in region) for k in (b,a)},
               veto=[[c,p,s,v[a]/v[b]-1.] for c in dates for p,q in rows[c]["regional"].items()
                     for s,v in q.items() if v[a]>1.05*v[b]])
        assert len(region)==233 and item["regional"]["matched"]==231
        for k in rows[dates[0]]["positions"][tag]:
            positions={c:rows[c]["positions"][tag][k] for c in dates}
            ordinary=[positions[c]["whole"] for c in primary]
            item[k]=dict(mean=np.mean([q["rmse"] for q in ordinary]),
                         before=np.mean([q["original"] for q in ordinary]),
                         wins=sum(q["rmse"]<q["original"] for q in ordinary),
                         single=sum(q["single"]["gain"]>0. for q in ordinary),
                         scales={z:sum(q["scales"][z]>0. for q in ordinary)
                                 for z in ordinary[0]["scales"]},
                         hourly=sum(q["hours"]["original"]>q["hours"]["trial"] for q in ordinary),
                         veto=[[c,p,q["rmse"]/q["original"]-1.] for c,r in positions.items()
                               for p,q in r.items() if q["rmse"]>1.05*q["original"]])
        print(tag,item["legacy"]["mean"],item["platform"]["mean"],len(item["regional"]["veto"]))
    loc,zone=group+"-positions.json",group+"-region.json"
    save(loc,normalize({k:{i:r[i] for i in ("files","controls","positions")} for k,r in rows.items()}))
    save(zone,normalize({k:r["regional"] for k,r in rows.items()}))
    with patch.object(gate.pair,"get",gate.get):
        check=gate.pair.truth(list(arms))
    for a in arms:
        assert check["stats"]["whole"][a]["wins"]+check["stats"]["whole"][a]["losses"]==21
    comp=group+"-competitor.json"
    save(comp,normalize(check))
    save(group+"-summary.json",normalize(dict(results=public,competitor=check["stats"],
            receipts={f:sha(HERE/f) for f in [loc,zone,comp]})))


if __name__=="__main__":
    if sys.argv[1]=="score":
        review(sys.argv[2],(REF,TEST,*sys.argv[3:]))
    elif sys.argv[2] in FINE:
        flow.instrument(sys.argv[1],sys.argv[2][:-1],2)
    else:
        with patch.object(flow,"Capture",Extent):
            flow.instrument(*sys.argv[1:],1)
