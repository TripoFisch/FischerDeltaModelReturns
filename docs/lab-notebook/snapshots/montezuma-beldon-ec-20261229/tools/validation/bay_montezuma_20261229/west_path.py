"""Verification-only western tidal path on the archived DSM2 water."""
from collections import Counter
import json
import h5py
import numpy as np

from fdmr_adapters.cdec import to_utc
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from gate_clock import fit, OMEGA
from marsh import MC, HERE, TR, CASES, save, sha, package, clock
from path_score import load

SITES=("MAL","GZL","HUN","BDL")
SEGMENTS=(("port","MAL"),("port","GZL"),("port","HUN"),("MAL","CSE"),
          ("GZL","HUN"),("HUN","BDL"),("HUN","NSL"),("BDL","NSL"),
          ("BDL","marsh_side"),("NSL","marsh_side"),("CSE","NSL"))


def measured(c,t,freq,obs,receipts):
    item={}
    for label in ("stage","support"):
        raw=MC/(c+"-west-"+freq+"-"+label+".json")
        receipts[raw.name]=sha(raw)
        data=json.loads(raw.read_bytes())
        for s in (SITES if label=="stage" else ("BDL",)):
            values={}
            rows=[r for r in data if r["stationId"]==s and t[0]<=to_utc(r["date"])<=t[-1]]
            counts=Counter(to_utc(r["date"]) for r in rows)
            for r in rows:
                assert r["durCode"]==freq
                stamp=to_utc(r["date"])
                if counts[stamp]>1 or r["date"]!=r["obsDate"] or (r["dataFlag"] or "").strip():
                    continue
                if r["value"] is None:
                    continue
                if label=="stage":
                    assert r["units"]=="FEET" and r["SENSOR_NUM"]==1
                    if abs(r["value"])<20:
                        values[stamp]=float(r["value"])
                elif 1<=r["value"]<=60000:
                    values[stamp]=float(r["value"])
            item[s+"_"+label]=dict(returned=len(rows),usable=len(values))
            if label=="stage":
                obs[s]=np.array([values.get(k,np.nan) for k in t])
    return item


def hydro(c,t,y):
    folder=package(c)/("run" if c!="nov19" else "20261119T1200Z-asof")
    positions=json.loads((TR/(c+"-flags.json")).read_bytes())
    loc={v["site"]:(v["channel"],v["x"]/.3048) for v in positions.values() if v["site"] in (*SITES,"NSL","CSE")}
    assert len(loc)==6
    check={}
    with h5py.File(folder/"output/hist_fc_mss.h5","r") as h:
        chans=list(h["hydro/input/channel"][:]["chan_no"])
        cp=h["hydro/geometry/hydro_comp_point"][:]
        flow=h["hydro/data/channel flow"]
        z=h["hydro/data/inst water surface"]
        t0=tidefile_start(flow.attrs["start_time"][0])
        dt=int(interval_s(flow.attrs["interval"][0]))
        idx=(t-t0)//dt
        np.testing.assert_array_equal(t,t0+idx*dt)
        window=slice(idx[0],idx[-1]+1,3)
        for s,(channel,d) in loc.items():
            rows=cp[cp["channel"]==1+chans.index(channel)]
            rows=rows[np.argsort(rows["distance"])]
            x=rows["distance"].astype(float)
            j=np.clip(np.searchsorted(x,d),1,len(rows)-1)
            i0,i1=rows["comp_index"][j-1:j+1]-1
            assert x[0]<=d<=x[-1]
            u=(d-x[j-1])/(x[j]-x[j-1])
            series=(1-u)*z[window,int(i0)].astype(float)+u*z[window,int(i1)].astype(float)
            if s in ("CSE","NSL"):
                check[s]=abs(y[s]-series).max()
                assert check[s]<1e-5
            else:
                y[s]=series
    return dict(control_max_ft=check,locations_ft=loc)


def score(t,obs,y,need):
    def phase(a,b):
        return np.angle(np.exp(1j*(b["phase"]-a["phase"])))*60/OMEGA[0]
    result=dict(gauges={},differences={})
    for a in (*SITES,"NSL","marsh_side","CSE"):
        ok=np.isfinite(obs[a]+y[a])
        r=result["gauges"][a]=dict(n=ok.sum())
        if r["n"]>=need:
            q,p=fit(t[ok],obs[a][ok]),fit(t[ok],y[a][ok])
            r.update(minutes=phase(q,p),amp_ratio=p["amplitude_ft"]/q["amplitude_ft"],
                     demeaned_rmse_ft=(obs[a][ok]-y[a][ok]).std())
    for a,b in SEGMENTS:
        ok=np.isfinite(obs[a]+obs[b]+y[a]+y[b])
        r=result["differences"][a+"_"+b]=dict(n=ok.sum())
        if r["n"]>=need:
            q=phase(fit(t[ok],obs[a][ok]),fit(t[ok],obs[b][ok]))
            p=phase(fit(t[ok],y[a][ok]),fit(t[ok],y[b][ok]))
            r.update(observed_min=q,simulated_min=p,added_miss_min=p-q)
    return result


def main():
    output=dict(cases={},requests=json.loads((MC/"west-urls.json").read_bytes()))
    for c in CASES:
        t,obs,m,_=load(c)
        y=m["hydro"]
        rec=output["cases"][c]=dict(proof=hydro(c,t,y),sha256={})
        for f,n in (("E",400),("H",200)):
            flags=measured(c,t,f,obs,rec["sha256"])
            mask=(t%(900 if f=="E" else 3600))==0
            subset=lambda x:{k:v[mask] for k,v in x.items()}
            rec[f]=score(t[mask],subset(obs),subset(y),n)
            rec[f]["support"]=flags
        print(c,{k:round(float(r["added_miss_min"]),1) for k,r in rec["E"]["differences"].items() if "added_miss_min" in r})
    for f in ("E","H"):
        summary=output[f]={}
        for a,b in SEGMENTS:
            key=a+"_"+b
            data=[r[f]["differences"][key] for r in output["cases"].values() if "added_miss_min" in r[f]["differences"][key]]
            if data:
                summary[key]=dict(windows=len(data),**{q:np.median([r[q] for r in data]) for q in ("observed_min","simulated_min","added_miss_min")})
    save("western-time.json",output)


if __name__=="__main__":
    main()
