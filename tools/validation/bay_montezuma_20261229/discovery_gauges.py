"""Two actual level records versus fixed external and resident stage definitions."""
import json
import sys
import numpy as np

from discovery_fetch import ROOT,SITES
from gate_clock import fit,OMEGA
from marsh import HERE,MC,CASES,sha,clock,save
from node197_geometry import normalize

BANDS={"whole":(0.,336.),"five":(0.,120.),"week2":(168.,336.)}
TESTS=("exterior","interior","profile","minus50","plus50")
BODY=("DBI","DBD","DBI_minus_DBD")


def locations():
    r=json.loads((HERE/"discovery-gauge-support.json").read_bytes())
    station=r["sites"]["DBI"]
    geom=json.loads((HERE/"node-197-geometry.json").read_bytes())
    length=geom["traces"]["east"]["trials"]["center"]["length"]
    p=station["east_chainage"]
    weight={"exterior":0.,"interior":1.,"profile":p/length,"minus50":(p-50.)/length,"plus50":(p+50.)/length}
    assert 0<weight["minus50"]<weight["plus50"]<1
    return weight,r


def archive(c,arm):
    data=json.loads((HERE/(c+"-"+arm+"-trace.json")).read_bytes())
    law=data["equation"]["law"]
    path=MC/"step/newton"/(c+"-"+arm+"-ports.npz")
    assert sha(path)==law["sha"] and data["valid"]
    lo,hi=clock(c)
    with np.load(path) as f:
        n,p,z,w,e,q=f["trace"].T
    start=data["issue"]
    assert data["parameters"]["start"]==lo-(start-1)*300
    assert start==(2064 if c=="nov19" else 2016) and len(n)==data["last"]+1 and data["parameters"]["final"]==hi
    ts=np.arange(lo+900,hi+1,900)
    k=start+np.arange(3,len(n)-start,3)
    assert len(k)==len(ts) and k[-1]==len(n)-1
    return ts,p[k]/.3048,z[k]/.3048,w[k]/.3048,e[k],q[k]


def alignment(t,o,m):
    x=fit(t,o)
    y=fit(t,m)
    d=(y["phase"]-x["phase"])
    amp=x["amplitude_ft"]
    delta=y["amplitude_ft"]-amp
    ok=min(amp,y["amplitude_ft"])>=.01
    return dict(observed_ft=amp,simulated_ft=y["amplitude_ft"],amplitude_error_ft=delta,
        lag_minutes=(np.angle(np.exp(1j*d))*60./OMEGA[0] if ok else None))


def error(t,o,m,baseline):
    d=m-o
    e=d-d.mean()
    return dict(pairs=len(d),observed=o.mean(),simulated=m.mean(),
          observed_std=o.std(),simulated_std=m.std(),bias=d.mean(),raw_rmse=np.mean(d*d)**.5,
          rmse=np.mean(e*e)**.5,mae=np.abs(e).mean(),peak=np.max(abs(e)),median=np.median(abs(e)),
          tide=alignment(t,o,m))


def series(t,obs,y,band):
    lo,hi=BANDS[band]
    h=(t-t[0]+900)/3600.
    mask=(h>lo)&(h<=hi)&np.isfinite(obs)
    ok=mask.copy()
    for signal in y.values():ok &= np.isfinite(signal)
    assert mask.sum()==ok.sum()
    if ok.sum()<400 or np.ptp(t[ok])<2*24*3600:return dict(n=ok.sum())
    result=dict(n=ok.sum(),by_arm={})
    target=obs[ok]
    ref=y["base"][ok]
    rx=ref-target
    for arm,row in y.items():
        d=row[ok]-target
        k=int(np.argmax(abs((d-d.mean())**2-(rx-rx.mean())**2)))
        keep=np.arange(len(d))!=k
        hourly=(t[ok]%3600)==0
        out=error(t[ok],target,row[ok],ref)
        out["influence_at"]=int(t[ok][k])
        for label,sample in (("without_peak",keep),("hourly",hourly)):
            assert sample.sum()>=96
            out[label]=dict(n=sample.sum(),base_rmse=rx[sample].std(),rmse=d[sample].std())
        result["by_arm"][arm]=out
    return result


def comparisons(c,arms,weight,src):
    f=ROOT/(c+"-checked.npz")
    assert sha(f)==src["digest"]
    records={a:archive(c,v) for a,v in arms.items()}
    with np.load(f) as data:
        t=data["t"]
        outside=data["DBI"]
        inside=data["DBD"]
    for key,value in records.items():np.testing.assert_array_equal(t,value[0])
    actual=dict(DBI=outside,DBD=inside,DBI_minus_DBD=outside-inside)
    result={}
    for kind,w in weight.items():
        models={k:dict(DBI=x[2]*(1.-w)+w*x[1],DBD=x[1],DBI_minus_DBD=(x[2]-x[1])*(1.-w))
                for k,x in records.items()}
        result[kind]={}
        for site in BODY:
            result[kind][site]={band:series(t,actual[site],{k:v[site] for k,v in models.items()},band)
                   for band in BANDS}
    return result


def compare(values,kind,band,site,arm):
    pairs=[x[kind][site][band]["by_arm"] for x in values.values()
                  if arm in x[kind][site][band].get("by_arm",{})]
    def column(k,a):
        return np.array([v[a][k] for v in pairs])
    base=column("rmse","base")
    trial=column("rmse",arm)
    gain=base-trial
    _tide=[v[arm]["tide"]["lag_minutes"] for v in pairs]
    def phase(a):
        x=[v[a]["tide"]["lag_minutes"] for v in pairs]
        return None if None in x else np.median(np.abs(x))
    def ordinary(k):return np.mean(column(k,arm))
    def robust(k):return np.mean([v[arm][k]["base_rmse"]-v[arm][k]["rmse"] for v in pairs])
    return dict(n=len(pairs),win=np.sum(gain>0.),loss_over_5=np.sum(trial>base*1.05),
        rmse=trial.mean(),base=base.mean(),peak_change=(trial/base-1).max(),mae=ordinary("mae"),
        offset=ordinary("bias"),peak=np.max(column("peak",arm)),observed=ordinary("observed"),
        observed_amplitude=np.mean([v[arm]["tide"]["observed_ft"] for v in pairs]),
        median_abs_amplitude_error=np.median(np.abs([v[arm]["tide"]["amplitude_error_ft"] for v in pairs])),
        gain=gain.mean(),hourly_gain=robust("hourly"),trimmed_gain=robust("without_peak"),
        median_abs_lag=phase(arm),prior_abs_lag=phase("base"))


def summary(values):
    common=set.intersection(*(set(v["exterior"]["DBI"]["whole"]["by_arm"]) for v in values.values()))
    report={}
    for arm in sorted(common):
        q=report[arm]={}
        for support in TESTS:
            rows=q[support]={}
            for band in BANDS:
                block=rows[band]={}
                for site in BODY:
                    block[site]=compare(values,support,band,site,arm)
            d=rows["whole"]
            stages=[d[x] for x in SITES]
            head=d["DBI_minus_DBD"]
            def robust(group):
                return all(np.mean([r[k] for r in group])>1.e-8 for k in ("gain","hourly_gain","trimmed_gain"))
            local=(robust(stages) or robust([head]))
            acceptable=all(x["loss_over_5"]<len(values)/2 and x["median_abs_lag"] is not None
                          and x["median_abs_lag"]<=x["prior_abs_lag"]+15 for x in stages)
            both=[]
            for case in values.values():
                scores=[case[support][n]["whole"]["by_arm"] for n in SITES]
                both.append(all(v[arm]["rmse"]<=v["base"]["rmse"]*1.05 for v in scores))
            rows.update(stage_gain=robust(stages),head_gain=robust([head]),
                no_large_regression=sum(both),support=bool(local and acceptable and sum(both)>len(values)/2))
        q["all_support"]=all(q[k]["support"] for k in TESTS)
    return report


def main(name,*arms):
    weights,meta=locations()
    values={}
    for c in CASES:
        path=lambda arm:HERE/(c+"-"+arm+"-trace.json")
        if not all(path(a).exists() for a in ("nbase",*arms)):continue
        variants=dict(base="nbase",**{k:k for k in arms})
        values[c]=comparisons(c,variants,weights,meta["sources"][c])
    assert values
    result=summary(values)
    for a,v in result.items():
        q=v["exterior"]["whole"]
        print(a,"cases",len(values),v["all_support"],[(k,round(q[k]["rmse"],4),
            q[k]["median_abs_lag"]) for k in BODY])
    save(name+"-measures.json",normalize(dict(weights=weights,details=values)))
    save(name+"-summary.json",normalize(dict(checksum=sha(HERE/(name+"-measures.json")),
                         cases=list(values),reported=result)))


if __name__=="__main__":main(*sys.argv[1:])
