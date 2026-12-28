"""Separate excessive daily salt penetration from hour-to-hour changes."""
from pathlib import Path
import sys
import hashlib
import json
from collections import Counter
import numpy as np

HERE = Path(__file__).resolve().parent
PORT = HERE.parent/"bay_port_20261227"
sys.path.insert(0,str(PORT))
import align
import match

METERS = ("MAL","CLL","EMM")


def metrics(items, site, key):
    if not items:
        return {"days":0}
    counts = Counter(int(t) for r in items for t in r[site]["t"])
    x,y,e,w,days = [],[],[],[],[]
    for r in items:
        a = r[site][key]
        b = r[site]["observed"]
        x.extend(a-a.mean())
        y.extend(b-b.mean())
        e.extend(a-b)
        w.extend([1/counts[t] for t in r[site]["t"]])
        days.extend([float((a-b).mean())]*len(a))
    x,y,e,days = map(np.asarray,(x,y,e,days))
    assert np.allclose(x-y+days,e)
    assert np.isclose(e@e,days@days+(x-y)@(x-y))
    # Same support for all seven lag choices. Restrict to consecutive hours.
    complete = [r for r in items if len(r[site][key])==24 and np.all(np.diff(r[site]["t"])==3600)]
    lags,rotations = {},[]
    if complete:
        for r in complete:
            a = r[site][key]
            rotations.extend([abs(float(np.roll(a,k).mean()-a.mean())) for k in range(-3,4)])
        for shift in range(-3,4):
            pairs = []
            for r in complete:
                a = r[site][key]
                b = r[site]["observed"]
                pairs.extend(zip(a[3+shift:21+shift]-a.mean(), b[3:21]-b.mean()))
            aa,bb = np.array(pairs).T
            if min(aa.std(),bb.std())>0:
                lags[str(shift)] = float(np.corrcoef(aa,bb)[0,1])
    return dict(days=len(items), observations=len(e), times=len(counts),
                bias=float(e.mean()), rms=float(np.mean(e**2)**.5),
                day_fraction=float((days@days)/(e@e)), within_day_rms=float(np.mean((x-y)**2)**.5),
                amplitude_ratio=float(x.std()/y.std()), unique_bias=float(np.average(e,weights=w)),
                unique_rms=float(np.average(e**2,weights=w)**.5),complete=len(complete),
                rotation_peak=max(rotations,default=None),lag_correlations=lags,
                best_lag_h=int(max(lags,key=lags.get)) if lags else None)


def report(batch):
    stats = {"days":len(batch)}
    for s in METERS:
        stats[s] = {m:metrics(batch,s,m) for m in ("promoted","dsm2")}
        held = [r for r in batch if r[s]["hold"]]
        stats[s]["with_hold"] = len(held)
        if held:
            stats[s]["hold_comparison"] = {k:metrics(held,s,k)
                                            for k in ("last","promoted","dsm2")}
    if batch:
        stats["margin"] = {}
        for m in ("observed","promoted","dsm2"):
            means = np.array([[r[s][m].mean() for s in METERS] for r in batch])
            stats["margin"][m] = dict(mean_over_threshold=(means.mean(axis=0)-2640).tolist(),
              reversals=int(np.sum(np.any(np.diff(means,axis=1)>0,axis=1))),
              inland=int(np.sum(means[:,-1]>=2640)))
    return stats


def evaluate():
    path = PORT/"exposure.json"
    d = json.loads(path.read_bytes())["aligned"]
    source,digest = match.load()
    assert d["source"]==digest
    cases = []
    for label,c in d["cohorts"].items():
        rows = {s:align.pair(source[label][s])[1] for s in METERS}
        idx = {s:{(r["issue"],r["lead"]):r for r in rows[s] if abs(r["reading"]-r["target"])<=900} for s in METERS}
        for day in c["days"]:
            issue,h = day["issue"],day["hour"]
            keys = [(issue,i) for i in range(h,h+24) if all((issue,i) in idx[s] for s in METERS)]
            assert len(keys)==day["n"]
            obj = dict(failed=day["promoted"]["reach"]=="landward",group=label,h=h)
            for i,s in enumerate(METERS):
                z = [idx[s][k] for k in keys]
                obj[s] = {"t":np.array([r["reading"] for r in z]),"hold":all(r["last"] is not None for r in z)}
                if obj[s]["hold"]:
                    obj[s]["last"] = np.array([r["last"] for r in z])
                for m in ("observed","promoted","dsm2"):
                    obj[s][m] = np.array([r[m] for r in z])
                    assert abs(obj[s][m].mean()-day[m]["means"][i])<1.e-7
            cases.append(obj)
    assert len(cases)==80 and sum(r["failed"] for r in cases)==22
    out = {"source":digest,"hashes":{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
           for p in (Path(__file__),path,Path(align.__file__),Path(match.__file__))}}
    for k,fail in (("miss",True),("found",False)):
        part = [r for r in cases if r["failed"]==fail]
        out[k] = dict(total=report(part),
                      leads={str(h):report([r for r in part if r["h"]==h]) for h in range(24,120,24)},
                      groups={g:report([r for r in part if r["group"]==g]) for g in source})
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
