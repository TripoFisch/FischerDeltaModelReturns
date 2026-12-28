"""Summarize common daily and quarter-hour support from the mixed-clock replays."""
from pathlib import Path
import json

import numpy as np
from archive_cases import read,HERE,CASES,sha

MODELS=("free","original","hours","reduced","reduced_hours")
BANDS={"all":(1,14),"1-2":(1,2),"3-5":(3,5),"6-10":(6,10),"11-14":(11,14),"first":(1,7),"last":(8,14)}


def load(k):
    hist,archive,receipt=read(k)
    path=HERE/("cadence-"+k+".json")
    info=json.loads(path.read_bytes())
    assert info["water"]==hist["water_sha256"] and info["archive"]==receipt
    assert info["start"]==hist["analysis_cutoff_utc"] and info["free_origin"]==hist["free_origin_state_sha256"]
    for p in [HERE/"archive_cases.py",HERE/"occupied.py",HERE/"advance.py",path.with_suffix(".npz"),
              HERE.parent/"assimilation/forecast_origin.py",HERE.parent/"bay_port_20261227/capture.py",
              HERE.parents[2]/"python/fdmr_plugins/transport/assimilate.py"]:
        assert info["sha256"][p.name]==sha(p),p
    with np.load(path.with_suffix(".npz"),allow_pickle=False) as d:
        results=dict(d)
    assert set(results)==set(MODELS)
    assert np.array_equal(archive["times"],np.arange(info["start"]+900,info["end"]+1,900))
    assert np.array_equal(results["free"],archive["free_legacy"])
    assert np.array_equal(results["original"],archive["once_legacy_10km_legacy"])
    for name,r in info["checks"].items():
        assert r["forecast"]["residual"]<=1.e-6
        if name!="free":
            assert r["window"]["residual"]<=1.e-6
        if name.endswith("hours"):
            assert r["earlier_gate_match"]==[True]
        if "reuse" in r:
            assert r["origin_hash"]==info["checks"][r["reuse"]]["origin_hash"]
            assert np.array_equal(results[name],results[r["reuse"]])
        assert results[name].shape==(1344,8) and np.isfinite(results[name]).all() and results[name].min()>=-1.e-8
    return info,archive,results,sha(path)


def error(values,obs,ok):
    table=values.reshape(14,96,8)
    y=obs.reshape(14,96,8)
    mask=ok.reshape(14,96,8)
    n=mask.sum(axis=1)
    d=table-y
    measured=np.where(mask,y,0.).sum(axis=1)
    keep=(n>=48)
    assert np.all(measured[keep]>0)
    sums=np.where(mask,d,0.).sum(axis=1)
    signed=sums[keep]/n[keep]
    if not keep.any():
        return {}
    return dict(daily_mae=float(abs(signed).mean()),daily_bias=float(signed.mean()),
                daily_relative=float(abs(sums[keep]/measured[keep]).mean()),
                daily_rms=float(np.sqrt(np.mean(signed**2))),quarter_rms=float(np.sqrt(np.mean(d[mask]**2))),
                quarter_mae=float(abs(d[mask]).mean()))


def summarize(obs,values):
    # No hourly or station filling. A day qualifies only on wholly common model support.
    def group(valid):
        keep=(valid.reshape(14,96,8).sum(axis=1)>=48)
        valid=valid&keep.repeat(96,axis=0)
        def subset(selected):
            n=selected.reshape(14,96,8).sum(axis=1)
            out=dict(samples=int(selected.sum()),station_days=int((n>=48).sum()))
            if not out["station_days"]:
                return out
            out["methods"]={k:error(v,obs,selected) for k,v in values.items() if k!="held" or
                            np.isfinite(v[selected]).all()}
            out["departures"]={k:float(abs(values[k][selected]-values["original"][selected]).mean())
                               for k in ("hours","reduced","reduced_hours")}
            return out
        events={k:subset(valid&(days>=lo)&(days<=hi)) for k,(lo,hi) in BANDS.items()}
        sites={k:subset(valid&(indices==j)) for j,k in enumerate(names)}
        return dict(bands=events,sites=sites)
    names=obs["station_names"].tolist()
    obs=obs["observed"]
    days=1+np.arange(len(obs))[:,None]//96
    indices=np.arange(len(names))[None,:]
    ok=np.isfinite(obs)&(obs>=0)
    return dict(common=group(ok),with_hold=group(ok&np.isfinite(values["held"])&(values["held"]>=0)))


def evaluate():
    out={}
    for k in CASES:
        info,obs,values,digest=load(k)
        values["held"]=obs["persistence"]
        changes={}
        for left,right in (("original","hours"),("reduced","reduced_hours")):
            a,b=(info["checks"][name]["analysis"] for name in (left,right))
            retained=lambda r:{g["name"] for g in r["gauges"] if "innovation" in g}
            changes[left]=dict(old=a["used"],new=b["used"],added=sorted(retained(b)-retained(a)),
                     removed=sorted(retained(a)-retained(b)),inventory=[a["salt_added"],b["salt_added"]])
        out[k]=dict(hash=digest,gauges=changes,**summarize(obs,values))
    return dict(events=out,sha256={p.name:sha(p) for p in [Path(__file__),HERE/"archive_cases.py"]})


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
