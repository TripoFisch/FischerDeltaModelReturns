"""Score the gauge projection using the original transport operator."""
from pathlib import Path
import json
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_antioch_20261227"))
import transect_scores as scores
import exchange
from placement import interpolate

SITES=("EMM","ANH","PCT")
STATES={"free":1,"analysis":2}


def load(case):
    old,obs,rows,sha=scores.load(case)
    path=HERE/("emmaton-"+case+".json")
    info=json.loads(path.read_bytes())
    loc=scores.HERE/"placement.json"
    assert info["sources"]=={loc.name:scores.digest(loc),"transect-"+case+".json":sha}
    probes=json.loads(loc.read_bytes())["events"][case]
    assert info["case"]==case
    assert all(info[k]==old[k] for k in ("control","water","origin","end","channels"))
    for p in (HERE/"emmaton.py",path.with_suffix(".npz"),HERE.parent/"assimilation/forecast_origin.py"):
        assert scores.digest(p)==info["sha256"][p.name]
    with np.load(path.with_suffix(".npz"),allow_pickle=False) as raw:
        data=dict(raw)
    assert np.array_equal(data["t"],obs["t"]) and np.array_equal(data["water_time"],obs["water_time"])
    names=info["columns"]
    assert len(names)==len(set(names))
    for state in STATES:
        a=data[state]
        assert a.shape==(len(data["t"]),len(names)) and np.isfinite(a).all()
        data[state]={label:a[:,j] for j,label in enumerate(names)}
    for site in SITES:
        cfg=info["stations"][site]
        assert cfg["projected"]==probes[site]["line"]["fraction"]*cfg["length"]
    return info,data,obs,rows,probes,scores.digest(path)


def diff(d,pred,y):
    return scores.components(d,pred-y)


def measurements(info,data,obs,rows,probes,site):
    days,ok,held=scores.supported(info,obs,rows,site)
    a=obs[site]
    estimate=interpolate(probes[site]["line"]["fraction"],a[:,3:])
    result={}
    for band,(lo,hi) in scores.BANDS.items():
        mask=ok&(days>=lo)&(days<=hi)
        d=days[mask]
        subset=result[band]=dict(days=len(np.unique(d)),n=len(d))
        if not len(d):
            continue
        y=a[mask,0]
        if held is not None:
            subset["held"]=diff(d,held,y)
        subset["estimate"]=diff(d,estimate[mask],y)
        if band=="all":
            assert abs(subset["estimate"]["daily"]["mae"]-probes[site]["projected"]["daily"]["mae"])<1e-6
        native={}
        for mode,index in STATES.items():
            positions=native[mode]=dict(reference=a[mask,index],projected=data[mode][site+"-exact"][mask],
                                         cell=data[mode][site+"-cell"][mask])
            subset[mode]={name:diff(d,x,y) for name,x in positions.items()}
        subset["movement"]={name:diff(d,value,native["free"][name]) for name,value in native["analysis"].items()}
        subset["interpolation_difference"]=diff(d,native["analysis"]["projected"],estimate[mask])
    harmonic=dict(n=int(ok.sum()),coverage=float(ok.mean()),days=result["all"]["days"])
    if harmonic["days"]>=10 and harmonic["coverage"]>=.75:
        h=(data["t"][ok]-info["origin"])/3600
        for pos,x in [("reference",a[:,2]),("projected",data["analysis"][site+"-exact"])]:
            signal=exchange.contrast(h,np.column_stack([a[ok,0],a[ok,1],x[ok]]))
            harmonic[pos]=signal
            if "analysis" in signal:
                amps=signal["amplitudes"]
                signal["absolute_error"]=abs(amps["observed"]-amps["analysis"])
    return dict(bands=result,harmonic=harmonic)


def evaluate():
    events={}
    for case in scores.CASES:
        info,data,obs,rows,probes,receipt=load(case)
        sites={s:measurements(info,data,obs,rows,probes,s) for s in SITES}
        events[case]=dict(receipt=receipt,sites=sites)
    sources=[Path(__file__),Path(scores.__file__),Path(exchange.__file__),scores.HERE/"placement.py"]
    return dict(events=events,sha256={p.name:scores.digest(p) for p in sources})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
