"""Independent current forecast for the Hudson plus the Bay issue."""

from pathlib import Path
from datetime import timedelta
import hashlib
import json

import numpy as np
import pandas as pd
from observation import checked, load, stamp, iso, SITES
from observed import finite, layers
from new_profiles import window
from lunar import astronomical
import fortnight

DAY = 240
fortnight.DAY = DAY
LUNAR = ("N2","Q1")


def assemble(site):
    checked(site+".json")
    meta = load(site+".json")["stations"][0]
    assert meta["id"] == site
    dep = meta["deployments"]
    assert dep["orientation"]=="up" and dep["sample_interval"]==360
    start = stamp(str(window(site).date()))
    bins = meta["bins"]["bins"]
    assert len(bins)>=6 and all(r["qc_flag"]==1 for r in bins)
    assert all(r["num"]==j+1 for j,r in enumerate(bins))
    assert np.all(np.diff([r["depth"] for r in bins])<0)
    raw = []
    for i in range(4):
        key = site+"-"+str(i)+".json"
        checked(key)
        raw.append(load(key))
    for key, r in json.loads(Path("new-profiles.json").read_text()).items():
        if key.startswith(site+"-"):
            b = (Path("profiles")/key).read_bytes()
            assert hashlib.sha256(b).hexdigest() == r["sha256"]
            raw.append(json.loads(b))
    channel = {}
    for part in raw:
        assert part["metadata"]["id"].upper()==site
        for x in part["data"]:
            t = stamp(x["t"])
            assert start<=t<start+42*1440
            j = int(x["b"])-1
            assert 0<=j<len(bins)
            key = (t,j)
            assert key not in channel
            channel[key] = (x["s"],x["d"])
    # Preserve actual sample offsets. Represent missing six-minute slots
    # explicitly. No interpolation enters the observations or the fit.
    actual = np.unique([k[0] for k in channel])
    assert stamp(dep["first_good_data"])<=actual[0]
    assert actual[-1]<=stamp(dep["last_good_data"])
    assert actual[0]<start+6 and actual[-1]>=start+42*1440-6
    times = [actual[0]]
    for t in actual[1:]:
        gap = t-times[-1]
        assert gap >= 5
        while t-times[-1]>7:
            times.append(times[-1]+6)
        assert t-times[-1] >= 5
        times.append(t)
    t = np.array(times)
    idx = {x:i for i,x in enumerate(t)}
    speed = np.full((len(t),len(bins)),np.nan)
    angle = speed.copy()
    for (ts, j), (s,d) in channel.items():
        if s is None or not str(s).strip() or not 0<=float(s)<=600:
            continue
        if float(s)>0 and (d is None or not str(d).strip() or not 0<=float(d)<=360):
            continue
        speed[idx[ts],j] = float(s)/100
        angle[idx[ts],j] = (float(d) if float(s)>0 else 0.)-float(dep["flood_direction_degrees"])
    return t,speed,angle,start


def test(site, data, variant):
    t,speed,angle,start = data
    rotate = {"plus":10,"minus":-10}.get(variant,0)
    x = speed*np.cos(np.radians(angle-rotate))
    x = x[:,1:-2] if variant=="inner" else x[:,:-1]
    if x.shape[1]<4:
        return [],[],dict(site=site,stress=variant,reason="insufficient bins")
    y = layers(x)
    issue = start+28*1440
    earlier = t < issue
    target = t[~earlier]
    assert abs(len(target)-DAY*14) <= 1
    valid = finite(y)
    coverage = [float(np.mean(valid[(t>=start+k*14*1440)&(t<start+(k+1)*14*1440)]))
                for k in (0,1,2)]
    check = dict(site=site,stress=variant,first=iso(t[0]),issue=iso(issue),last=iso(t[-1]),
                 early=coverage[0],prior=coverage[1],target=coverage[2],bins=x.shape[1],
                 gaps=int((~valid).sum()),irregular=int((np.diff(t)!=6).sum()))
    if min(coverage)<.8:
        return [],[],dict(**check,reason="coverage")
    cutoff = issue-(1440 if variant=="gap" else 0)
    p = {}
    for days in (14,28):
        use = (t>=issue-days*1440)&(t<cutoff)
        assert t[use].max()<target.min()
        for name, extra in (("base",()),("lunar",LUNAR)):
            v, cond = astronomical(t[use],y[use],target,extra,False)
            assert np.isfinite(v).all() and cond<1000
            p[name+str(days)] = v
    last = np.flatnonzero(t<cutoff)[-1]
    if valid[last]:
        p["hold"] = np.broadcast_to(y[last], (len(target),2))
    days, runs = [],[]
    fortnight.evaluate(site, variant, target, y[~earlier], p, days, runs)
    return days, runs, dict(**check,reason="usable")


if __name__ == "__main__":
    daily, results, checks = [],[],[]
    for name in SITES:
        full = assemble(name)
        for variant in ("primary","gap","plus","minus","inner"):
            ds, rs, inf = test(name, full, variant)
            daily.extend(ds)
            results.extend(rs)
            checks.append(inf)
    for label, rows in (("daily",daily),("scores",results),("coverage",checks)):
        df = pd.DataFrame(rows).rename(columns={"month":"stress"})
        df.to_csv("transfer-"+label+".csv", index=False, float_format="%.10g")
    print(pd.DataFrame(results).query("month=='primary'")[[
         "site","method","rmse","final","flood_lost","ebb_lost","flood_penalty","ebb_penalty","hits","false"
    ]].round(4).to_string(index=False))
