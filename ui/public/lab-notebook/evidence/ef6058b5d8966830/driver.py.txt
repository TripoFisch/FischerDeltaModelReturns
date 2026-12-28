"""Separate daily offsets, tide, spatial uncertainty and sea forcing on identical intervals."""
from pathlib import Path
import json
import numpy as np

from sampling import CASES, HERE, read, paired
import position


def compare(t, m, o, origin, hold=None):
    ok = np.isfinite(o) & np.isfinite(m)
    if not ok.any():
        return {"n":0}
    d = ((t-origin-1)//86400).astype(int)
    err = (m-o)[ok]
    means = {}
    demeaned = np.full_like(m,np.nan)
    observed = np.full_like(m,np.nan)
    bias = float(err.mean())
    mean_ss = 0.
    for i in sorted(set(d[ok])):
        ix = ok & (d==i)
        mm,oo = float(m[ix].mean()),float(o[ix].mean())
        means[str(i+1)] = dict(n=int(ix.sum()), model=mm, measured=oo, difference=mm-oo)
        mean_ss += int(ix.sum())*(mm-oo-bias)**2
        demeaned[d==i] = m[d==i]-mm
        observed[ix] = o[ix]-oo
    residual = demeaned[ok]-observed[ok]
    ss = float(err@err)
    terms = np.array([len(err)*bias**2,mean_ss,residual@residual])
    assert np.isclose(ss,terms.sum(),atol=1e-6)
    def rms(x):
        return float(np.mean(x*x)**.5)
    out = dict(n=len(err),bias=bias,rmse=rms(err), daily=means,
               fraction=(terms/ss).tolist() if ss>1e-8 else None,
               daily_mae=float(np.mean([abs(v["difference"]) for v in means.values()])),
               within_day_rms=rms(residual), observed_swing=rms(observed[ok]),
               model_swing=rms(demeaned[ok]))
    if hold is not None:
        out["hold_rms"] = rms(o[ok]-hold)
    out["leads"] = {f"{lo}-{hi}":rms((m-o)[ix])
                    for lo,hi in ((1,2),(3,5),(6,10),(11,14)) if (ix:=(ok & (d>=lo-1) & (d<hi))).any()}
    # Positive shift means the model pattern occurs later than the measured one.
    ix = np.flatnonzero(np.isfinite(observed))
    ix = ix[(ix>=24)&(ix<len(t)-24)]
    if len(ix)>=48 and np.isfinite(demeaned).all() and np.std(observed[ix])>0:
        correlations = [(shift,float(np.corrcoef(observed[ix],demeaned[ix+shift])[0,1]))
                        for shift in range(-24,25) if np.std(demeaned[ix+shift])>1e-9]
        if correlations:
            out["lag_minutes"],out["peak_correlation"] = max(correlations,key=lambda x:x[1])
            out["lag_minutes"] *= 15
            out["zero_correlation"] = dict(correlations).get(0)
            out["lag_n"] = len(ix)
    return out


def evaluate():
    loc = position.evaluate()["sites"]
    pct = loc["PCT"]["nearest"][0]
    assert pct["channel"]==438 and pct["cross_m"]<pct["half_width_m"]
    reports = {}
    for case in CASES:
        data,ref,_,holds,trial = read(case)
        with np.load(HERE/(case+"-profile.npz"),allow_pickle=False) as f:
            values = dict(f)
        origin = data["origin"]
        t = values["t"]
        assert np.array_equal(t,np.arange(origin+900,data["end"]+1,900))
        stations = trial["stations"]
        out = dict(stations=stations,diagnostic={})
        for key in stations:
            m,o = values[key].T
            last = holds.get(key)
            score = compare(t,m,o,origin,last[1] if last else None)
            for r in ref["rows"]:
                if r["gauge"]!=key:
                    continue
                day = score["daily"][str(r["lead_day"]+1)]
                assert day["n"]==r["samples"]
                assert np.allclose([day["model"],day["measured"]],[r["assimilated"],r["measured"]],atol=1e-7,rtol=0)
            out["diagnostic"][key] = score
        k = next(k for k in stations if k.endswith("Port Chicago"))
        s = stations[k]
        assert (s["channel"],s["up"],s["down"])==(438,362,358)
        assert abs(s["length"]-pct["hydraulic_m"])<.01
        out["upstream_m"] = s["x"]-pct["station_m"]
        model,obs = values[k].T
        profile = values["profile"]
        proxy = np.array([np.interp(pct["fraction"],np.arange(5)/4.,row) for row in profile])
        out["projected"] = compare(t,proxy,obs,origin)
        out["bracket_rmse"] = [compare(t,v,obs,origin)["rmse"] for v in profile.T]
        out["gradient_per_km"] = float(np.mean(profile[:,-1]-profile[:,0])*1000/s["length"])
        out["sea_nodes"] = [n for n in values if n.startswith("node")]
        assert out["sea_nodes"]==["node361"]
        raw = values["mrz"]
        assert trial["MRZ"]["units"] in ([],["uS/cm"])
        by = {int(when):v for when,v in raw}
        assert len(by)==len(raw)
        sea = values["node361"]
        actual = np.array([by.get(q,np.nan) for q in t])
        out["sea"] = compare(t,sea,actual,origin)
        out["sea_samples"] = len(raw)
        mask = np.isfinite(obs)&np.isfinite(actual)
        if mask.any():
            out["paired_gradient"] = dict(n=int(mask.sum()),model=float((sea-model)[mask].mean()),
                                          measured=float((actual-obs)[mask].mean()))
        reports[case]=out
    return dict(cases=reports, sha256=paired.hashes([Path(__file__),HERE/"position.py",HERE/"sampling.py",
                               HERE/"lines.json",*[HERE/(c+"-profile.npz") for c in CASES]]))


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
