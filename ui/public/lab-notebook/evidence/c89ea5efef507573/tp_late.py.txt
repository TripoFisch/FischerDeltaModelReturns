"""Prior controllers, later observations. No hold or recalibration for recovered stations."""
import sys
import numpy as np

import november_check as previous
import tp_operator as op
import tp_switch as ts
import gate_scores as gs
from node197_geometry import normalize
from node_recheck import trace
from marsh import MC,HERE,sha,save,clock

CASE="nov19"
ARMS=("nbase","dnodes","dcommon","dfraction","drelay","dsuction","intfull","inthalf")


def arrays(t,sites):
    records={}
    signed={}
    absent=[]
    position={}
    _,x=op.projections()
    w=1.-2.*x["platform"]/op.projections()[0]
    j=sites.index("TPP")
    for a in ARMS:
        f=HERE/(CASE+"-"+a+"-trace.json")
        if not f.exists():
            absent.append(a)
            continue
        r=trace(CASE,a)
        ref=MC/(CASE+"-"+a+".npz")
        assert sha(ref)==r["forecast"]
        with np.load(ref) as m:
            np.testing.assert_array_equal(t,m["t"])
            records[a]=m["y"]
            assert np.isfinite(records[a]).all()
        with ts.repeat(CASE,a) as v,ts.repeat(CASE,"nbase") as original:
            np.testing.assert_array_equal(v["times"],original["times"])
            np.testing.assert_array_equal(v["applied"][0],original["applied"][0])
            if "intake" in r:
                take=v["times"]<=clock(CASE)[0]
                np.testing.assert_array_equal(v["applied"][take],original["applied"][take])
            sample,node,cell=v["ec"].T
            np.testing.assert_allclose(sample,records[a][:,j],rtol=1.e-10)
            position[a]=w*node+(1.-w)*cell
            first=np.flatnonzero((v["applied"]!=original["applied"]).any(axis=1))
            signed[a]=dict(source=sha(f),output=sha(ref),commands=r["operations"],
                  first_change_s=int(v["times"][first[0]]-clock(CASE)[0]) if len(first) else None)
    assert len(records)>=6 and "nbase" in records
    return records,position,signed,absent


def cases(t,sites,data,observed):
    h=(t-clock(CASE)[0])/3600.
    result={}
    for b,(lo,hi) in gs.ts.BANDS.items():
        mask=(h>lo)&(h<=hi)
        rows={}
        for j,k in enumerate(sites):
            valid=mask&np.isfinite(observed[:,j])
            if valid.sum()<24:continue
            sel=observed[valid,j]
            row=rows[k]=dict(n=valid.sum(),mean=sel.mean(),values={})
            for a,p in data.items():
                row["values"][a]=op.error(p[valid,j],sel)
        summary={}
        for a in data:
            left=np.array([r["values"]["nbase"]["rmse"] for r in rows.values()])
            right=np.array([r["values"][a]["rmse"] for r in rows.values()])
            if len(left)==0:continue
            summary[a]=dict(n=len(rows),mean=right.mean(),
                mae=np.mean([r["values"][a]["mae"] for r in rows.values()]),
                wins=(right<left).sum(),ties=(right==left).sum(),max_loss=(right/left-1.).max(),
                losses={site:float(e) for site,e in zip(rows,right/left-1.) if e>.05})
        result[b]=dict(sites=rows,regional=summary)
    return result


def local(t,y,values):
    valid=np.isfinite(y)
    out=dict(n=valid.sum())
    if valid.sum()<24:return out
    adj=valid[:-1]&valid[1:]
    x=abs(np.diff(y)[adj])
    if x.size:
        out.update(jumps=dict(n=len(x),maximum=x.max(),median=np.median(x),zero=(x==0).sum()))
    for where,u in (("whole",valid),("hourly",valid&(t%3600==0))):
        if u.sum()<24:continue
        out[where]={a:dict(n=u.sum(),**op.error(v[u],y[u]),
                      single=op.influential(v[u],values["nbase"][u],y[u],t[u]))
                    for a,v in values.items()}
    return out


def run():
    t,sites,old,merged=previous.evidence()
    assert len(sites)==len(set(sites))
    y,p,files,skip=arrays(t,sites)
    with np.load(previous.ARCHIVE) as raw:
        arch=raw["archive"]
        service=raw["service"]
    extended=np.where(np.isfinite(old),np.nan,merged)
    counts={}
    for j,k in enumerate(sites):
        earlier=np.isfinite(old[:,j])
        onfile=np.isfinite(arch[:,j])
        later=np.isfinite(service[:,j])
        counts[k]=dict(launch=earlier.sum(),overlap=(~earlier&onfile).sum(),
                          extra=(~earlier&~onfile&later).sum(),merged=np.isfinite(merged[:,j]).sum())
    output=dict(tables=sha(previous.ARCHIVE),launch=sha(gs.PRIOR/"nov19-observed.npz"),
         signatures=files,missing=skip,support=counts,checks={})
    ix=sites.index("TPP")
    for tag,obs in (("launch",old),("additional",extended),("all",merged)):
        table=cases(t,sites,y,obs)
        scores=table["whole"]["regional"]
        output["checks"][tag]=dict(results=table,platform=local(t,obs[:,ix],p),
                     original=local(t,obs[:,ix],{a:v[:,ix] for a,v in y.items()}))
        print(tag,counts["TPP"],[(a,round(v["mean"],2),v["wins"]) for a,v in scores.items()])
    save("tp-late-checks.json",normalize(output))


if __name__=="__main__":run()
