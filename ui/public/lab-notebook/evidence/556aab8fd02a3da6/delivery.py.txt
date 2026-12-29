"""Separate changes in 25-hour means, intra-block motion and directional EC delivery."""
import json
import numpy as np

import gate_scores as gs
from marsh import MC, HERE, CASES, clock, save, sha
from tidal_scores import BANDS

ARMS=("base","bend","bank45","barct","deepct","reedct")
SITES=("CSE","SSI","MSL","NSL","HUN")
OPERATORS=(*SITES,"other")


def residual(z,y,x):
    e=z-x
    ref=y-x
    return dict(n=len(e),measured=x.mean(),modeled=z.mean(),bias=e.mean(),
                low=z.min(),high=z.max(),observed_low=x.min(),observed_high=x.max(),
                amplitude=z.std(),observed_amplitude=x.std(),rmse=np.sqrt(np.mean(e**2)),
                reference=np.sqrt(np.mean(ref**2)),mse_change=np.mean(e**2-ref**2))


def split(e,baseline,indices,offset):
    groups=(indices+offset)//100
    n=np.bincount(groups)
    def account(d,mask):
        weights=np.bincount(groups,weights=d)
        total=np.square(d[mask]).sum()
        counts=np.bincount(groups[mask],minlength=n.size)
        active=counts>0
        block=weights[active]/n[active]
        raw=np.square(block)*counts[active]
        broad=raw.sum()
        return total,broad,total-broad
    def calculate(mask):
        if mask.sum()<24:return {"n":mask.sum()}
        now,m,w=account(e,mask)
        before,m0,w0=account(baseline,mask)
        changed=now-before
        dom=bool(changed>0 and (m-m0)>=2*changed/3)
        return dict(n=mask.sum(),sse=now,mean_sse=m,swing_sse=w,reference_sse=before,
                    mean_change=m-m0,swing_change=w-w0,change=changed,dominated=dom)
    return dict(all=calculate(np.ones(e.size,bool)),complete=calculate(n[groups]>=80))


def analyze(take,z,y,x):
    k=np.flatnonzero(take&np.isfinite(x))
    if k.size<24:return {"n":k.size}
    out=residual(z[k],y[k],x[k])
    e=z[k]-x[k]
    ref=y[k]-x[k]
    change=e**2-ref**2
    j=np.argmax(abs(change))
    out.update(influential_quarter=k[j]+1,mse_without_largest=(change.sum()-change[j])/(k.size-1),
               issue=split(e,ref,k,0),half=split(e,ref,k,50))
    out["mean_driven"]=bool(all(out[a]["all"]["dominated"] for a in ("issue","half"))
                  and out["mse_without_largest"]>0)
    return out


def reversal(take,q,q0,obs):
    good=take&np.isfinite(obs)
    edges=good[1:]&good[:-1]
    def locate(v):
        return np.flatnonzero(edges&(v[1:]*v[:-1]<0))+1
    actual=locate(obs)
    def report(v):
        crossings=locate(v)
        return dict(n=len(crossings),quarters=(crossings+1).tolist(),
                    within_one=sum(any(abs(k-crossings)<=1) for k in actual))
    return dict(n=good.sum(),measured=(actual+1).tolist(),base=report(q0),model=report(q),
                disagreement=((obs[good]*q[good])<0).sum(),zero=(obs[good]==0).sum())


def outlet(mask,flow,opened,front,back):
    """Instantaneous gate state at step end, outlet volume integrated over the step.

    Conductivity is reported each quarter hour. A sample pair is needed
    to span a quarter, excluding only the first interval after launch.
    """
    result={}
    ix=np.repeat(mask,3)
    for direction,vol,source in (("in",300*np.maximum(0.,flow),front),
                                 ("out",300*np.maximum(0.,-flow),back)):
        prev=np.repeat(np.r_[np.nan,source[:-1]],3)
        end=np.repeat(source,3)
        for mode,active in (("all",ix),("closed",ix&~opened),("other",ix&opened)):
            v=vol[active].sum()
            d=result[direction+"_"+mode]=dict(m3=v,steps=active.sum())
            ok=active&np.isfinite(prev)
            fit=vol[ok].sum()
            if fit>0:
                d.update(supported_m3=fit,
                         previous=prev[ok]@vol[ok]/fit,following=end[ok]@vol[ok]/fit)
        assert np.isclose(result[direction+"_all"]["m3"],
                          result[direction+"_closed"]["m3"]+result[direction+"_other"]["m3"])
    return result


def read(c,a,t,names):
    key=c+"-"+a
    item=MC/c/(key+"-monitor.npz")
    trace=json.loads((HERE/(key+"-trace.json")).read_bytes())
    assert sha(item)==trace["monitor_sha256"]
    with np.load(item) as m,gs.get(c,a) as sim:
        pressure=m["stages"]
        flow=m["flow"][:,1,1].astype(float)
        np.testing.assert_array_equal(t,sim["t"])
        np.testing.assert_array_equal(t,pressure[2::3,0])
        assert np.all(np.diff(pressure[:,0])==300)
        assert names==m["labels"].tolist()
        y={s:sim["y"][:,names.index(getattr(gs,s))] for s in SITES}
        y.update(other=m["other"],q=pressure[2::3,6]*gs.CFS,
                 open=pressure[:,7]>0,volume_rate=flow)
        np.testing.assert_array_equal(y["MSL"],m["msl"])
        for field in y.values():assert np.isfinite(field).all()
    assert trace["gross_to_marsh_m3"]==300*np.maximum(flow,0).sum()
    assert trace["gross_to_river_m3"]==300*np.maximum(-flow,0).sum()
    return y,dict(monitor=sha(item),network=sha(MC/(key+".npz")))



def case(c):
    observations=gs.PRIOR/(c+"-observed.npz")
    checked=MC/(c+"-checked.npz")
    start,stop=clock(c)
    with np.load(observations) as o,np.load(checked) as meter:
        t=o["t"]
        h=(t-start)/3600.
        assert np.array_equal(t,np.arange(start+900,stop+1,900))
        assert np.array_equal(t,meter["t"][1:])
        names=o["names"].tolist()
        x={s:o["actual"][:,names.index(getattr(gs,s))] for s in SITES}
        x["other"]=x["MSL"]
        q=meter["NSL20"][1:]*gs.CFS
    fingerprints=dict(geometry={},observations=sha(observations),discharge=sha(checked))
    detail={}
    for a in ARMS:
        y,fingerprints["geometry"][a]=read(c,a,t,names)
        if a=="base":original=y
        # Controller input is identical. Pressure-responsive radial positions may differ.
        fingerprints["geometry"][a]["realized_state_changes"]=np.sum(y["open"]!=original["open"])
        by_band=detail[a]={}
        for title,(lo,hi) in BANDS.items():
            take=(h>lo)&(h<=hi)
            m={s:analyze(take,y[s],original[s],x[s]) for s in OPERATORS}
            r=by_band[title]=dict(sites=m,directions=outlet(take,y["volume_rate"],y["open"],y["MSL"],y["other"]),
                                 reversal=reversal(take,y["q"],original["q"],q),flow_sign={})
            for sign,part in (("positive",q>0),("negative",q<0),("all",np.isfinite(q))):
                k=take&part
                support=k&np.isfinite(x["NSL"])
                flow=r["flow_sign"][sign]=dict(meter={"n":k.sum()},conductivity={"n":support.sum()})
                if k.sum()>=24:
                    flow["meter"]=residual(y["q"][k],original["q"][k],q[k])
                if support.sum()>=24:
                    flow["conductivity"]=residual(y["NSL"][support],original["NSL"][support],x["NSL"][support])
    save(c+"-delivery.json",dict(signatures=fingerprints,measurements=detail))
    return detail


def compact(row):
    out={"sites":{}}
    for s,data in row["sites"].items():
        if data["n"]<24:continue
        d=out["sites"][s]={k:data[k] for k in ("n","rmse","bias","reference","mse_change","mean_driven","mse_without_largest")}
        for phase in ("issue","half"):
            x=data[phase]
            change=x["all"]["change"]
            if abs(change)>1e-8:
                d[phase+"_mean_fraction"]=x["all"]["mean_change"]/change
            d[phase+"_supported"]=x["complete"].get("dominated")
    out["exchange"]={s:v for s,v in row["directions"].items() if s.endswith("_all")}
    return out


def main():
    summary={}
    for c in CASES:
        record=case(c)
        reduced={a:{k:compact(b) for k,b in v.items()} for a,v in record.items()}
        summary[c]=dict(hash=sha(HERE/(c+"-delivery.json")),bands=reduced)
        r=reduced["barct"]["whole"]["sites"]
        print(c,[(s,round(v["rmse"]-v["reference"],1),v["mean_driven"]) for s,v in r.items()])
    save("delivery-summary.json",summary)


if __name__=="__main__":main()
