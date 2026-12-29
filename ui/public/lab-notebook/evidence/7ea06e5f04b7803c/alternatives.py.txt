"""Development only. Keep current error distinct from an event classification."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from issue import samples, sealed, stamp
from seal import profile
from vector import readings, survey, matrix, prediction, score, finite


def series():
    for name,site,issue,h,a in survey():
        yield name,site,issue,h,a,None
    proof=json.loads(Path("predictions.json").read_bytes())
    for m in json.loads(Path("histories.json").read_bytes()):
        site=m["site"]
        issue=stamp(m["start"])+28*1440
        h=samples(m,False)
        a=samples(m,True)
        frozen={k:v[a[0]-issue] for k,v in sealed(site,"primary",proof).items()}
        yield ("bay" if site.startswith("SFB") else "external"),site,issue,h[:3],a[:3],frozen


def train(t,x,start):
    # The final seven days precede launch. No post-launch observations here.
    ok=np.isfinite(x).all((1,2))
    A=matrix(t-t[0])
    b=np.linalg.lstsq(A[ok],x[ok].reshape(-1,4),rcond=None)[0]
    tide=(A@b).reshape(-1,2,2)
    def ratio(model,target):
        signal=np.var(model[ok])
        return float(signal/(signal+np.var((target-model)[ok])))
    mean=x.mean(1)
    minor=np.linalg.eigh(np.cov(mean[ok],rowvar=False))[1][:,0]
    along=ratio(tide.mean(1)[:,1],mean[:,1])
    power=ratio(tide.mean(1)@minor,mean@minor)
    split=ratio(tide[:,0,0]-tide[:,1,0],x[:,0,0]-x[:,1,0])
    use=t<start-7*1440
    valid=ok[~use]
    r=dict(side=along,root=np.sqrt(along),minor=power,contrast=split,
           hard="joint",choice="joint",soft=0.,n=int(valid.sum()))
    if valid.sum()>=.8*7*240 and (use&ok).sum()>=.8*21*240:
        methods=["joint","spin","interact"]
        p,_=prediction(t[use],x[use],t[~use],methods)
        residuals={k:(p[k][valid,:,0]-x[~use][valid,:,0]) for k in methods}
        def loss(k):
            return np.mean(residuals[k]**2)
        a=residuals["joint"]
        d=residuals["spin"]-a
        w=-np.sum(a*d)/np.sum(d*d) if np.any(d) else 0.
        r.update(hard=min(methods[:2],key=loss),choice=min(methods,key=loss),soft=np.clip(w,0,1))
    return r


def codes(v,cut):
    hit=(v.max(1)>=cut)&(v.min(1)<=-cut)
    return np.where(hit,np.sign(v[:,0]),0)


def filters(at,y,z,site,group,log):
    v=y[:,:,0]
    # Keep only scheduled neighbours. A missing value is not evidence.
    def neighbor(c,i):
        q=np.roll(c,i)
        return np.where(abs(at-np.roll(at,i))==abs(i)*6,q,0)
    def confirmed(c):
        return (c!=0)&((neighbor(c,-1)==c)|(neighbor(c,1)==c))
    for cut in (.01,.02,.04):
        actual=codes(v,cut)
        sustained=confirmed(actual)
        pred={k:codes(z[k][:,:,0],cut) for k in ("joint","spin","interact")}
        for k,q in pred.items():
            support=sum((neighbor(q,i)==q).astype(int) for i in range(-2,3))
            for tag,keep in [("base",q!=0),("pair",confirmed(q)),("majority",support>=3),
                             ("agreement",pred["joint"]==pred["spin"])]:
                call=np.where(keep,q,0)
                signed=(actual!=0)&(actual==call)
                false=finite(v)&(call!=0)&(actual==0)
                wrong=finite(v)&(call!=0)&(actual==-call)
                log.append(dict(site=site,group=group,cut=cut,method=k,rule=tag,
                                observed=int((actual!=0).sum()),sustained=int(sustained.sum()),
                                hit=int(signed.sum()),kept=int((sustained&signed).sum()),
                                false=int(false.sum()),wrong=int(wrong.sum())))


def main():
    rows,events,inputs=[],[],[]
    for group,site,issue,h,a,frozen in series():
        print(group,site,flush=True)
        x=profile(h,"primary")
        at=a[0]
        r=train(h[0],x,issue)
        inputs.append(dict(dataset=group,site=site,**r))
        z,_=prediction(h[0],x,at,["joint","spin","interact"])
        if frozen:
            for key in z:
                np.testing.assert_allclose(z[key],frozen[key],rtol=0.,atol=1.e-10)
        for name in ("hard","choice"):
            z[name]=z[r[name]]
        for key in ("side","root","minor","contrast","soft"):
            z[key]=z["joint"]+r[key]*(z["spin"]-z["joint"])
        y=readings(a[1],a[2],False,0)
        filters(at,y,z,site,group,events)
        part=[]
        score(group,site,issue,at,y,z,"primary",part,[])
        for row in part:
            take=(at<issue+5*1440)&finite(y[:,:,0])
            row["first5"]=np.sqrt(np.mean((y[take,:,0]-z[row["method"]][take,:,0])**2))
            rows.append(row)
    ref=pd.concat([pd.read_csv("../tidal-vector/vector-scores.csv"),pd.read_csv("scores.csv")])
    def view(d):
        idx=["dataset","site","method"]
        cols=["samples","rmse","signed_hits","false","flood_penalty","ebb_penalty"]
        return d.query('label=="primary" and method in ["joint","spin"]').set_index(idx).sort_index()[cols]
    frame=pd.DataFrame(rows)
    a,b=view(frame),view(ref)
    assert len(inputs)==30 and a.index.equals(b.index)
    np.testing.assert_allclose(a,b,rtol=1.e-8,atol=1.e-11,equal_nan=True)
    stats=[]
    for group,g in frame.groupby("dataset"):
        base=g[g.method=="joint"].set_index("site").rmse
        for name,d in g.groupby("method"):
            change=d.rmse.values/base.loc[d.site].values-1
            r=dict(group=group,method=name,n=len(d),wins=int((change< -1.e-9).sum()),
                   loss5=int((change>.05).sum()),largest=100*change.max(),mean=d.rmse.mean(),
                   day14=d.final.mean(),first5=d.first5.mean(),signed=d.signed_hits.sum(),
                   false=d.false.sum())
            for k in ("ebb","flood"):
                r[k]=(d[k+"_n"]*d[k+"_penalty"]).sum()/d[k+"_n"].sum()
            stats.append(r)
    for key,data in [("fit",inputs),("scores",frame),("summary",stats),("events",events)]:
        pd.DataFrame(data).to_csv("extra-"+key+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
