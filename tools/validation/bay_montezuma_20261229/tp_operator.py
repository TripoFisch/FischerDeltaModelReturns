"""One fully frozen channel trajectory. Every operator sees the same target times."""
import sys
import json
import numpy as np

from marsh import MC,HERE,CASES,sha,save,clock
from tp_profile import ci,ts,known
from replay_tide import PRIOR
from compare_west import BANDS

WINDOWS={**BANDS,"five":(0,120)}
SCALE=(.97,.995,1.005,1.03)
OBS=HERE/"tp-map-points.json"


def projections():
    m=json.loads(OBS.read_bytes())
    sites=dict(legacy=m["previous_distance_m"])
    for label,row in (("platform",m["physical"]),("stage",m["coordinates"]["stage_table"]["support"])):
        sites[label]=row["hydraulic"]
        for d in (10,50):
            for sign,x in zip(("lo","hi"),row["bracket_"+str(d)]):
                sites[f"{label}{d}{sign}"]=x
    return m["first_cell_length"],sites


def profile(c,split,base):
    arm=known(c,split)
    p=MC/(c+"-"+arm+"-profile.npz")
    proof=ts.trace(c,arm)
    assert proof["valid"] and proof["profiles"]["sha256"]==sha(p)
    with np.load(p) as d:
        np.testing.assert_array_equal(d["t"],base)
        head,u,v=d["section"][:,:3].T
        q=d["upflow"]
    dx,x=projections()
    assert abs(dx-proof["profiles"]["dx"])<1.e-8
    a,b=2.*(u-head),v-u
    slope=np.where(a*b>0.,np.sign(a)*np.minimum(abs(a),abs(b)),0.)
    incoming=np.where(q>0.,slope,0.)
    # This linear correction integrates to zero on [0, dx]. Both extrema
    # stay inside the neighboring envelope, including at a reversed flow.
    for s in (slope,incoming):
        assert np.all(u-.5*abs(s)>=np.minimum.reduce((head,u,v))-1.e-9)
        assert np.all(u+.5*abs(s)<=np.maximum.reduce((head,u,v))+1.e-9)
        np.testing.assert_allclose((u-.5*s)+(u+.5*s),2*u,rtol=1.e-12)
    y={"cell":u,"junction":head}
    for label,z in x.items():
        assert 0.<=z<=.5*dx
        w=1.-2.*z/dx
        y["linear_"+label]=w*head+(1.-w)*u
        y["limited_"+label]=u+incoming*(z/dx-.5)
        y["all_"+label]=u+slope*(z/dx-.5)
    with ts.repeat(c,arm) as r:
        np.testing.assert_allclose(r["ec"][:,0],y["linear_legacy"],rtol=1.e-10,atol=1.e-9)
        policy=r["applied"]
        times=r["times"]
    control=y["linear_legacy"]
    y=dict(legacy=control,**{n:w for n,w in y.items() if n!="linear_legacy"})
    if split:
        with ts.repeat(c,known(c,False)) as orig:
            np.testing.assert_array_equal(times,orig["times"])
            change=ts.changed(policy,orig["applied"])
        first=int(times[change[0]]) if len(change) else None
    else:
        assert proof["ec_peak"]<1.e-5 and proof["level_peak"]<1.e-8
        first=None
    return y,dict(arm=arm,valid=proof["valid"],proof=sha(HERE/(c+"-"+arm+"-trace.json")),
            residual=proof["transport"],water=proof["continuity"],first=first,
            positive=int((q>0).sum()),negative=int((q<0).sum()),zero=int((q==0).sum()),
            corrected=int((incoming!=0).sum())),q


def rmse(y):return np.sqrt(np.mean(y*y))


def error(x,o):
    e=x-o
    return dict(rmse=rmse(e),mae=np.mean(abs(e)),bias=e.mean(),modeled=x.mean(),
            anomaly=np.std(e),model_swing=np.std(x),peak=np.max(abs(e)))


def influential(x,r,o,t):
    k=int(np.argmax(abs((x-o)**2-(r-o)**2)))
    y=np.arange(len(t))!=k
    return dict(time=int(t[k]),record=o[k],gain=rmse(r[y]-o[y])-rmse(x[y]-o[y]))


def perturb(x,r,o):
    return {str(w):rmse(r-w*o)-rmse(x-w*o) for w in SCALE}


def split_response(c,t,y):
    z,s,_=profile(c,True,t)
    first=s["first"]
    first=first if first is not None else int(t[-1])+1
    def stats(mask):
        if not mask.any():return None
        d=(z[name]-y[name])[mask]
        return dict(n=len(d),peak=np.max(abs(d)),rms=rmse(d),peak_h=(t[mask][np.argmax(abs(d))]-t[0]+900)/3600.)
    report={}
    for name in y:
        report[name]={p:stats(m) for p,m in (("whole",np.ones(len(t),bool)),("pre",t<first),("post",t>=first))}
    return dict(solver=s,differences=report)


def runs(x):
    pairs=np.flatnonzero(np.diff(np.r_[False,x,False].astype(int)))
    return pairs.reshape(-1,2)


def case(c):
    path=PRIOR/(c+"-observed.npz")
    issue,end=clock(c)
    with np.load(path) as p:
        names=p["names"].tolist()
        j=names.index(ci.TP)
        assert not 2<=j<10
        t=p["t"]
        o=p["actual"][:,j]
        constant=p["hold"][j]
    assert t[0]==issue+900 and t[-1]==end and (np.diff(t)==900).all()
    y,s,q=profile(c,False,t)
    if c in ("aug19","oct03","nov02"):s["equivalent"]=split_response(c,t,y)
    with np.load(MC/(c+"-base.npz")) as p:
        np.testing.assert_array_equal(t,p["t"])
        np.testing.assert_allclose(y["legacy"],p["y"][:,j],rtol=0.,atol=1.e-5)
    if np.isfinite(constant):y["hold"]=np.full(len(t),constant)
    r=y["legacy"]
    hours=(t-issue)/3600.
    valid=np.isfinite(o)
    # Adjacent excursions are diagnostic only. Retain both the largest
    # two-sided excursion and all observed values in every primary score.
    corner=valid[2:]&valid[1:-1]&valid[:-2]&((o[:-2]-o[1:-1])*(o[2:]-o[1:-1])>0)
    spikes=[]
    if corner.any():
        where=np.flatnonzero(corner)+1
        magnitudes=abs(o[where]-.5*(o[where-1]+o[where+1]))
        for i in where[np.argsort(-magnitudes)[:3]]:
            spikes.append([int(t[i]),*o[i-1:i+2].tolist()])
    gaps=runs(~valid)
    out=dict(inputs=sha(path),index=j,site=names[j],solver=s,window=[issue,end],n=int(valid.sum()),
        missing=[[int(t[a]),int(t[b-1])] for a,b in gaps],spikes=spikes,details={})
    per_day={str(j+1):(j*24,(j+1)*24) for j in range(14)}
    selected={**WINDOWS,**per_day}
    for label,(a,b) in selected.items():
        ok=(hours>a)&(hours<=b)&valid
        n=int(ok.sum())
        row=out["details"][label]=dict(n=n)
        if n<(12 if label in per_day else 24):continue
        vals=o[ok]
        row.update(observed=vals.mean(),swing=vals.std(),values={})
        for k,x in y.items():
            entry=error(x[ok],vals)
            if label=="whole":
                entry["trim"]=influential(x[ok],r[ok],vals,t[ok])
                entry["stress"]=perturb(x[ok],r[ok],vals)
            row["values"][k]=entry
    # Nonoverlapping full 25-hour means, >= 24 paired values per block.
    means=[]
    for a in range(0,int(hours[-1])-24,25):
        take=(hours>a)&(hours<=a+25)&valid
        if take.sum()<24:continue
        means.append(dict(from_hour=a,n=int(take.sum()),observed=o[take].mean(),
              values={k:x[take].mean() for k,x in y.items()}))
    out["daily_tidal"]=means
    if means:
        z=np.asarray([p["observed"] for p in means])
        out["low_frequency"]={k:error(np.asarray([p["values"][k] for p in means]),z) for k in y}
    return out


def network(c):
    with np.load(PRIOR/(c+"-observed.npz")) as p,np.load(MC/(c+"-base.npz")) as v:
        np.testing.assert_array_equal(p["t"],v["t"])
        mask=np.isfinite(p["actual"])
        n=mask.sum(axis=0)
        assert p["actual"].shape==v["y"].shape
        y=v["y"]
        dif=y-p["actual"]
        h=p["hold"]-p["actual"]
        good=n>=24
        rms=np.sqrt(np.nansum(dif*dif,axis=0)/np.maximum(n,1))
        hold=np.sqrt(np.nansum(h*h,axis=0)/np.maximum(n,1))
        both=good&np.isfinite(p["hold"])
        return dict(digest=sha(MC/(c+"-base.npz")),n=int(good.sum()),hold=int(both.sum()),
              sum=float(rms[good].sum()),wins=int((rms[both]<hold[both]).sum()))


def review(details):
    legal=[c for c,d in details.items() if d["n"]>=24]
    all_sites={c:network(c) for c in details}
    rest={k:sum(v[k] for v in all_sites.values()) for k in ("n","hold","sum","wins")}
    def records(k):
        return [details[c]["details"]["whole"]["values"][k] for c in legal]
    original=records("legacy")
    candidates=details[legal[0]]["details"]["whole"]["values"]
    previous_hold=[details[c]["details"]["whole"]["values"].get("hold") for c in legal]
    def beats(v):
        return sum(bool(r["rmse"]<a["rmse"]) for r,a in zip(v,previous_hold) if a is not None)
    saved=beats(original)
    summary={}
    for name in candidates:
        if name=="hold":continue
        rows=records(name)
        neg=[(c,band,group["values"][name]["rmse"]/group["values"]["legacy"]["rmse"]-1.)
            for c in legal for band,group in details[c]["details"].items()
            if band in WINDOWS and group["n"]>=24 and group["values"][name]["rmse"]>1.05*group["values"]["legacy"]["rmse"]]
        wins=sum(1 for v,o in zip(rows,original) if v["rmse"]<o["rmse"])
        mean=np.mean([v["rmse"] for v in rows])
        base=np.mean([v["rmse"] for v in original])
        probe={str(q):np.mean([v["stress"][str(q)] for v in rows]) for q in SCALE}
        trimmed=np.mean([v["trim"]["gain"] for v in rows])
        smaller=np.mean([v["mae"] for v in rows])<np.mean([v["mae"] for v in original])
        delta=(mean-base)*len(rows)/rest["n"]
        summary[name]=dict(wins=wins,n=len(legal),hold=beats(rows),mean=mean,loss_over_five=neg,
            regional_mean=rest["sum"]/rest["n"]+delta,regional_wins=rest["wins"]-saved+beats(rows),
            smaller_mae=bool(smaller),gain_drop=trimmed,scaled=probe,
            passes=bool(mean<=.99*base and smaller and wins>=4 and 2*wins>len(rows)
                and not neg and trimmed>0 and min(probe.values())>0 and beats(rows)>=saved))
        summary[name].update({k:np.mean([r[k] for r in rows]) for k in ("bias","mae","anomaly","model_swing")})
    for key in ("limited","linear","all"):
        for d in (10,50):
            summary[key+"_platform"]["stable"+str(d)]=all(summary[key+"_platform"+str(d)+v]["passes"] for v in ("lo","hi"))
    return dict(legal=legal,control_network=all_sites,total=rest,
          withheld_qual="TPP is outside the paired archive, so no independent TPP head-to-head.",
          candidates=summary)


def main(*dates):
    data={c:case(c) for c in (dates or CASES)}
    label="tp-operators"+("-pilot" if dates else "")
    summary=review(data)
    for c,q in data.items():
        print(c,q["n"])
    for k in ("legacy","cell","linear_platform","limited_platform","all_platform","junction"):
        r=summary["candidates"][k]
        print(k,round(r["mean"],3),round(r["regional_mean"],5),r["wins"],r["passes"])
    if not dates:assert summary["total"]["n"]==233
    save(label+"-detail.json",data)
    save(label+"-summary.json",dict(support=sha(OBS),locations=projections(),details=sha(HERE/(label+"-detail.json")),**summary))


if __name__=="__main__":main(*sys.argv[1:])
