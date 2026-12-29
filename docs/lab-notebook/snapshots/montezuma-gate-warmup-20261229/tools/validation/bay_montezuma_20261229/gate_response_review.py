"""Attribute squared concentration loss using both directions of command exchange."""
import json
import sys
import numpy as np

import gate_scores as gs
from gate_response import HERE,MC,trace,commands,sha,clock,save
from tidal_scores import BANDS


def compare(c,full):
    start,end=clock(c)
    arms=["gcbase","gcpair","gchold","gcsend"]
    if full:arms+=["gclong","gcfrom"]
    files={a:trace(c,a) for a in arms}
    natural={a:commands(c,a) for a in arms}
    values={a:files[a]["response"] for a in arms}
    stamps=natural["gcbase"]["time"]
    for a in arms:
        np.testing.assert_array_equal(stamps,natural[a]["time"])
    difference=(natural["gcbase"]["applied"]!=natural["gcpair"]["applied"]).any(axis=1)
    log=dict(changes_after_issue=(difference&(stamps>start)).sum(),
             changes_before_issue=(difference&(stamps<=start)).sum(),
             negative=np.sum((natural["gcbase"]["applied"]<natural["gcpair"]["applied"])&(stamps[:,None]>start)))
    s=np.flatnonzero(difference&(stamps>start))
    if len(s):
        log["first_exchange"]=int(stamps[s[0]])
    for a in arms:
        row=files[a]
        assert min(values[a]["minimum"],row.get("minimum_island_ec",1.))>=0
        assert row["prescribed_equal"] and all(values[a][k]<1.e-6 for k in ("transfer","continuity","remainder"))
        assert row["island"]["gross_fraction"]<1.e-6 if row["storage"] else True

    source=gs.PRIOR/(c+"-observed.npz")
    with np.load(source) as p,np.load(MC/(c+"-checked.npz")) as checked:
        t=p["t"]
        h=(t-start)/3600.
        np.testing.assert_array_equal(t,np.arange(start+900,end+1,900))
        np.testing.assert_array_equal(t,checked["t"][1:])
        actual=p["actual"]
        names=p["names"].tolist()
        measured=checked["NSL20"][1:]*gs.CFS
    y={}
    water={}
    for a in arms:
        with gs.get(c,a) as model:
            np.testing.assert_array_equal(t,model["t"])
            y[a]=model["y"]
        f=MC/c/(c+"-"+a+"-monitor.npz")
        assert sha(f)==files[a]["monitor_sha256"]
        with np.load(f) as monitor:
            np.testing.assert_array_equal(t,monitor["stages"][2::3,0])
            water[a]=(monitor["flow"][:,1,1].astype(float),
                      monitor["stages"][2::3,6]*gs.CFS)
    scores={}
    for band,(lo,hi) in BANDS.items():
        here=(h>lo)&(h<=hi)
        outcomes=scores[band]=dict(near={},water={},stations={})
        for a,(outlet,q) in water.items():
            gross=300*outlet[np.repeat(here,3)]
            outcomes["water"][a]=dict(in_m3=np.maximum(0,gross).sum(),
                   out_m3=np.maximum(0,-gross).sum(),
                   nsl=gs.stats(q,measured,here))
        for j,name in enumerate(names):
            ok=here&np.isfinite(actual[:,j])
            if ok.sum()<24:continue
            e={a:y[a][ok,j]-actual[ok,j] for a in arms}
            mse={k:v@v/len(v) for k,v in e.items()}
            change=mse["gcpair"]-mse["gcbase"]
            results=outcomes["stations"][name]=dict(n=ok.sum(),rmse={a:np.sqrt(v) for a,v in mse.items()},
                  bias={a:v.mean() for a,v in e.items()},mse_change=change)
            if abs(change)>1.e-6:
                for tag,hold,send in (("after","gchold","gcsend"),("through","gclong","gcfrom")):
                    if hold not in arms:continue
                    results[tag]=dict(removal=(mse["gcpair"]-mse[hold])/change,
                                      recovery=(mse[send]-mse["gcbase"])/change)
            if name in (gs.MSL,gs.NSL,gs.HUN,gs.SSI,gs.CSE):
                outcomes["near"][name]=results
        outcomes["regional"]={a:np.mean([v["rmse"][a] for v in outcomes["stations"].values()]) for a in arms}
    primary={b:scores[b]["near"][gs.MSL] for b in ("whole","d3-5")}
    qualifies=all(p["mse_change"]>0 and min(p["after"].values())>=.5 for p in primary.values())
    digest=dict(case=c,observations=sha(source),commands=log,histories=values,qualifies=bool(qualifies),scores=scores)
    save(c+"-gate-response"+("-full" if full else "")+".json",digest)
    print(c,log,"qualifies",qualifies)
    for band,p in primary.items():print(band,{k:round(v,1) for k,v in p["rmse"].items()},p["after"])


if __name__=="__main__":compare(sys.argv[1],"full" in sys.argv)
