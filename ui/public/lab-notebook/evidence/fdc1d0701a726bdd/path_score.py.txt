"""Separate the tide brought in at the boundary from the error along each reach."""
from collections import Counter
from datetime import datetime, timezone
import json
import sys

import numpy as np
from fdmr_adapters.cdec import to_utc

from gate_clock import lag, port
from marsh import MC, HERE, CASES, save, clock, sha


def observed(c):
    start,end=clock(c)
    t=np.arange(start+900,end+1,900)
    records={}
    def track(name):
        raw=MC/(c+"-"+name)
        records[raw.name]=sha(raw)
        return raw
    with np.load(track("checked.npz")) as g:
        np.testing.assert_array_equal(t,g["t"][1:])
        out={s:g[s+"1"][1:] for s in ("CSE","MSL","NSL")}
    path=json.loads(track("path.json").read_bytes())
    for site in ("MRZ","ANH","RVB","SSI","EMM"):
        rows=[r for r in path if r["stationId"]==site and start<to_utc(r["date"])<=end]
        counts=Counter(to_utc(r["date"]) for r in rows)
        values={}
        for r in rows:
            assert r["SENSOR_NUM"]==1 and r["units"]=="FEET"
            stamp=to_utc(r["date"])
            if counts[stamp]>1 or r["date"]!=r["obsDate"] or (r["dataFlag"] or "").strip():
                continue
            if r["value"] is not None and abs(r["value"])<20:
                values[stamp]=float(r["value"])
        out[site]=np.array([values.get(i,np.nan) for i in t])
    amorco=json.loads(track("amorco.json").read_bytes())
    assert amorco["metadata"]["id"]=="9415102"
    readings={}
    for r in amorco["data"]:
        stamp=int(datetime.strptime(r["t"],"%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())
        assert start<=stamp<=end
        if stamp%1800 or stamp==start or r["q"]!="v" or r["f"]!="0,0,0,0" or not r["v"].strip():
            continue
        assert stamp not in readings
        readings[stamp]=float(r["v"])
    out["amorco"]=np.array([readings.get(i,np.nan) for i in t])
    port_values,p_hash=port(c)
    records[c+"-port.json"]=p_hash
    out["port"]=np.array([port_values.get(i,np.nan) for i in t])
    out.update(PCT=out["port"], river_side=out["MSL"],marsh_side=out["MSL"])
    return t,out,records


def stats(t,obs,model):
    ok=np.isfinite(obs+model)
    fit=lag(t,obs,model)
    if "minutes" in fit:
        diff=model[ok]-obs[ok]
        fit.update(m2_amplitude_ratio=fit["measured"]["amplitude_ft"]/fit["reference"]["amplitude_ft"],
                   offset_ft=diff.mean(),demeaned_rmse_ft=diff.std())
    return fit


def compare(t,obs,y):
    result={k:stats(t,v,y[k]) for k,v in obs.items()}
    reach={}
    for a,b in (("MRZ","amorco"),("MRZ","port"),("amorco","port"),("port","CSE"),("PCT","CSE"),
                ("CSE","MSL"),("CSE","river_side"),("CSE","marsh_side"),("MSL","NSL"),
                ("CSE","NSL"),("CSE","ANH"),("CSE","RVB"),("MRZ","CSE"),("MRZ","NSL")):
        ok=np.isfinite(obs[a]+obs[b]+y[a]+y[b])
        r=reach[a+"_"+b]=dict(n=ok.sum())
        if r["n"]<400:
            continue
        k=lag(t[ok],obs[a][ok],obs[b][ok])
        q=lag(t[ok],y[a][ok],y[b][ok])
        ratio=lambda d:d["measured"]["amplitude_ft"]/d["reference"]["amplitude_ft"]
        r.update(observed_min=k["minutes"],simulated_min=q["minutes"],added_miss_min=q["minutes"]-k["minutes"],
                 observed_ratio=ratio(k),simulated_ratio=ratio(q),relative_ratio=ratio(q)/ratio(k))
    return dict(gauges=result,segments=reach)


def load(c):
    t,obs,receipts=observed(c)
    receipt=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    f=MC/(c+"-path.npz")
    assert sha(f)==receipt["sha256"]
    m={}
    with np.load(f) as a:
        np.testing.assert_array_equal(t,a["t"][2::3])
        names=a["stations"].tolist()
        for field in ("own","hydro"):
            m[field]=y={k:a[field][2::3,j,0] for j,k in enumerate(names)}
            y["amorco"]=y["MRZ"]
        imposed=a["imposed"][2::3]
        dz={key:abs(r["MRZ"]-imposed).max() for key,r in m.items()}
        assert dz["own"]<1e-6
    return t,obs,m,dict(source_sha256=receipts,proof=receipt,terminal_minus_prescribed_max_abs_ft=dz)


def measure(c):
    t,obs,m,receipt=load(c)
    ans=dict(receipt=receipt)
    for model,y in m.items():
        x=ans[model]=compare(t,obs,y)
        print(c,model,"timing",{k:round(r["minutes"],1) for k,r in x["gauges"].items() if "minutes" in r})
        print(c,model,"amplitude",{k:round(r["m2_amplitude_ratio"],3) for k,r in x["gauges"].items() if "minutes" in r})
    return ans


def roll(rows):
    m={}
    for model in ("own","hydro"):
        m[model]={}
        for section,keys in (("gauges",("minutes","m2_amplitude_ratio","demeaned_rmse_ft")),
                             ("segments",("observed_min","simulated_min","added_miss_min","relative_ratio"))):
            summary=m[model][section]={}
            for code in rows[CASES[0]][model][section]:
                d=[row[model][section][code] for row in rows.values() if keys[0] in row[model][section][code]]
                r=summary[code]=dict(windows=len(d),n=sum(a["n"] for a in d))
                for k in keys:
                    if d:
                        vec=[a[k] for a in d]
                        r[k]=dict(min=min(vec),median=np.median(vec),max=max(vec),mean=np.mean(vec))
    return m


if __name__=="__main__":
    rows={c:measure(c) for c in sys.argv[1:] or CASES}
    if tuple(rows)==CASES:
        save("path-detail.json",rows)
        save("path-summary.json",roll(rows))
        save("path-requests.json",json.loads((MC/"path-urls.json").read_bytes()))
