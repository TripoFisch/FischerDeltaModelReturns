"""Compare tidal-day means. Missing inputs and observations do not receive a weight."""
from collections import Counter
from pathlib import Path
import numpy as np
import finite as f
from finite import n


def record(data, geometry, issue, end):
    original = n.evaluate_start(data, issue, end, geometry)
    base = original["panels"].get("freeport")
    if base is None:
        return original
    past, _ = n.history(data, issue)
    ahead = np.arange(1,100*len(base["lead"])+1)*n.DT
    incoming = f.anomalies(past, issue, ahead, original["lag"])
    assert all(np.all(v[:,0] <= issue) for v in past.values())
    result = base["pred"]
    for method, v in incoming.items():
        estimate = result["held"] + n.blocks(v)
        if method == "american":
            np.testing.assert_allclose(result[method], estimate, atol=1e-7, rtol=0)
        else:
            result[method] = estimate
    return original


def panel(rows, methods):
    keys = ("held","raw","american",*methods)
    group = [(r, r["panels"]["freeport"]) for r in rows
             if all(k in r["panels"].get("freeport",{}).get("pred",{}) for k in keys)]
    available = len(group)
    if not available:
        return {"used":0}
    obs = np.concatenate([p["obs"] for _,p in group])
    h = np.concatenate([p["lead"] for _,p in group])
    q = {k:np.concatenate([p["pred"][k] for _,p in group]) for k in keys}
    dates = np.concatenate([np.full(len(p["lead"]),r["issue"]) for r,p in group])
    complete = np.concatenate([np.full(len(p["lead"]),r["full"]) for r,p in group])
    stats = {}
    for label, terms in (("all",h>0),("1",h==1),("2",h==2),("3-6",(h>=3)&(h<=6)),("7-13",h>=7)):
        for prefix, use in (("",terms),("full_",terms & complete)):
            row = n.rolling.summarize(q,obs,use,dates)
            # The decision rule here uses the registered 12-block minimum.
            row["supported"] = row["paired"] >= 12
            stats[prefix+label] = row
    return dict(used=available, missing=len(rows)-available, bands=stats,
                negative={k:int((v<0).sum()) for k,v in q.items()},
                gap={k:int((~np.isfinite(v)).sum()) for k,v in q.items()})


def checks():
    # Infinite baseline has zero anomaly. Independent triangular volume check
    # at exact arrival and at arbitrary fractional delays, including signed input.
    volume = {}
    for delay in (3600.,3601.5,95129.5):
        t = np.unique(np.r_[0., delay, delay+f.WIDTH, delay+2*f.WIDTH,
                             np.arange(0, delay+2*f.WIDTH, 300)])
        for amplitude in (-12.,0.,12.):
            y = f.blend(amplitude,t,delay)
            assert np.all(y[t<=delay]==amplitude) and np.all(y[t>=delay+f.WIDTH]==0)
            actual = np.sum((y[1:]+y[:-1])*np.diff(t)*.5)
            expected = amplitude*(delay+f.WIDTH/2)
            np.testing.assert_allclose(actual, expected, atol=1e-7, rtol=0.)
            volume[str((delay,amplitude))] = float(actual)
    source = np.arange(-168*n.H,1,n.DT)
    lag = {n.V:21100.25,n.A:78251.5,n.W:12250.,n.C:15258.}
    inputs = {k:np.column_stack([source, np.full_like(source,150)]) for k in lag}
    lead = np.arange(300,330*n.H,300)
    for x in f.anomalies(inputs,0,lead,lag).values():
        assert np.all(x==0)
    inputs[n.V][-10:,1] += 5
    y = f.anomalies(inputs,0,lead,lag)
    before = lead<=lag[n.V]
    for k in f.METHODS:
        assert np.array_equal(y[k][before],y["american"][before])
    assert y["recent"][-1]==.5 and y["pulse"][-1]==0. and y["relay"][-1]==0.
    return volume


def evaluate():
    raw, geometry = n.inputs()
    summary = {}
    for period,(begin,end) in n.BOUNDS.items():
        rows = [record(raw[period],geometry,t,end) for t in range(begin+168*n.H,end,6*n.H) if t+n.H<=end]
        extrapolations = Counter(k for r in rows for k in r["extrapolated"])
        summary[period] = dict(starts=len(rows),full=sum(r["full"] for r in rows),
                        extrapolations=dict(extrapolations),common=panel(rows,f.METHODS),
                        **{key:panel(rows,(key,)) for key in f.METHODS})
    files = [Path(__file__),Path(f.__file__),Path(n.__file__),n.BUNDLE,n.BUNDLE.with_suffix(".json"),
             Path(n.rolling.__file__),Path(n.incoming.__file__),Path(n.transfer.__file__),n.PLAN]
    return dict(periods=summary,volumes=checks(),sha256={p.name:n.digest(p) for p in files})
