"""Separate boundary error and inland response with exact observation times."""
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/"bay_fork_water_20261227"))
from hydrometry import source, cycle, sha, fork

PATH=HERE/"estuary.npz"


def compare(t,y,pr):
    if len(t)<288 or t[-1]-t[0]<72*3600:
        return dict(n=len(t),supported=False)
    result=cycle(t,pr,y)
    return dict(n=len(t),supported=True,**result)


def calculate(t,y,sim,hold):
    ok=np.isfinite(y)
    v=y[ok]
    result=dict(n=len(v),missing=int((~ok).sum()))
    if not len(v):
        return result
    when=t[ok]
    result.update(first=int(when[0]),last=int(when[-1]),
                  max_gap=int(np.max(np.diff(when))) if len(v)>1 else None,
                  modes={k:compare(when,v,x[ok]) for k,x in sim.items()})
    if hold is not None:
        result.update(hold=float(hold[1]),hold_time=int(hold[0]),
                      hold_rms=float(np.mean((v-hold[1])**2)**.5),hold_centered=float(v.std()),
                      hold_mae=float(np.mean(abs(v-hold[1]))))
    return result


def evaluate():
    m=json.loads(PATH.with_suffix(".json").read_bytes())
    files=[PATH,HERE/"extract.py",BASE/"bay_november_20261227/hydro.json",
           BASE.parents[1]/"python/fdmr_plugins/dsm2/network.py"]
    assert m["hashes"]=={p.name:sha(p) for p in files}
    assert m["node"]==361
    with np.load(PATH,allow_pickle=False) as f:
        vals=dict(f)
    t,x,_,_,hashes=source()
    assert np.array_equal(vals["t"],np.r_[m["start"],t]) and t[-1]==m["end"]
    out,levels,measured={}, {}, {}
    for site in ("MRZ",*m["placements"]):
        for kind in ("gage_height","discharge"):
            if site=="MRZ" and kind=="discharge":
                continue
            tag=site+"_"+kind
            raw=vals[tag]
            assert len(raw)==m["inventory"][tag]["used"]
            past=raw[raw[:,0]<=m["start"]]
            hold=past[-1] if len(past) else None
            a={stamp:v for stamp,v,_ in raw if stamp>m["start"]}
            y=np.array([a.get(stamp,np.nan) for stamp in t])
            if (site,kind) in x:
                np.testing.assert_array_equal(y,x[site,kind])
            if site=="MRZ":
                effects={"boundary":vals["MRZ"][1:]}
            else:
                key=site if kind=="gage_height" else site+"_flow"
                matrix=vals[key][1:]
                effects=dict(DSM2=matrix.mean(axis=1),up=matrix[:,0],down=matrix[:,1])
                if ("DSM2",site) in x:
                    ix=1 if kind=="gage_height" else 0
                    prior=x["DSM2",site][ix]
                    np.testing.assert_array_equal(matrix if ix==1 else effects["DSM2"],prior)
                    own=x["original",site][ix]
                    effects["original"]=own.mean(axis=1) if ix==1 else own
            item=calculate(t,y,effects,hold)
            item["off_grid"]=len(a)-item["n"]
            out[tag]=item
            if kind=="gage_height" and item["n"]>=288:
                levels[site]=next(iter(effects.values()))
                measured[site]=y
    known=out["MRZ_gage_height"]
    y=measured["MRZ"]
    ok=np.isfinite(y)
    delta=levels["MRZ"][ok]-y[ok]
    median=float(np.median(delta))
    gate=dict(coverage=known["n"]/len(t)>=.95,gap=known["max_gap"]<=3600,
              endpoints=known["first"]-m["start"]<=900 and m["end"]-known["last"]<=900,
              datum=abs(median)<.5,different=bool(np.max(abs(delta))>.001))
    common=np.all(np.isfinite(list(measured.values())),axis=0)
    response={}
    for site,v in levels.items():
        rows={}
        for name,mask in (("joint",common),("boundary",ok&np.isfinite(measured[site]))):
            times=t[mask]
            stat=compare(times,measured[site][mask],v[mask])
            ref=compare(times,y[mask],levels["MRZ"][mask])
            if stat["supported"] and ref["supported"]:
                stat.update(growth=stat["response"]["ratio"]/ref["response"]["ratio"],
                   extra_phase_h=float((stat["response"]["hours"]-ref["response"]["hours"]+
                              fork.PERIODS[0]/2)%fork.PERIODS[0]-fork.PERIODS[0]/2))
            rows[name]=stat
        response[site]=rows
    files.extend([Path(__file__),PATH.with_suffix(".json"),BASE/"bay_fork_water_20261227/hydrometry.py"])
    return dict(start=m["start"],end=m["end"],qualifies=all(gate.values()),gate=gate,median=median,
                joint=int(common.sum()),growth=response,observations=out,previous=hashes,
                sha256={p.name:sha(p) for p in files})
