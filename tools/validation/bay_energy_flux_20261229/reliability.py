"""Development evaluation of signed counterflow and two-depth uncertainty."""
from pathlib import Path
from contextlib import chdir
import inspect
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from alternatives import series, profile, codes
import vector

ROOT = Path.cwd()
OLD = ROOT.parent/"turn-transfer"
BASES = ["joint","spin","interact"]
CUTS = (.01,.02,.04)


def law():
    """Extend the earlier fit without copying or modifying the archived routine."""
    src=inspect.getsource(vector.prediction)
    head="        spin = np.sum(turn(u)*v,axis=1)[:,None]"
    assert src.count(head)==1
    src=src.replace(head,head+"""
        speed2 = np.sum(u*u,axis=1)
        limit = speed2[:n][good].max()
        assert limit>0
        outside.append(speed2[n:]>limit)
        factor = speed2[:,None]/limit""")
    src=src.replace('if key in ("spin","orbit","both_bands"):', '''if key in ("cap","soften"):
                    f = np.maximum(1.,factor) if key=="cap" else 1.+factor
                    D = np.column_stack((D,spin*turn(u)/f))
                if key in ("spin","orbit","both_bands"):''')
    src=src.replace('("vector","spin","orbit"','("cap","soften","vector","spin","orbit"')
    assert src.count('"cap","soften","vector"')==2
    src=src.replace("n = len(t)","n = len(t)\n    outside=[]")
    src=src.replace("return out,cond","return out,np.any(outside,axis=0)")
    ns=vars(vector).copy()
    exec(compile(src,"envelope-fit","exec"),ns)
    return ns["prediction"]


def rms(x):
    return np.sqrt(np.mean(x*x))


def label(v,cut):
    return np.where((v[...,0]>=cut)&(v[...,1]<=-cut),1,
                    np.where((v[...,1]>=cut)&(v[...,0]<=-cut),-1,0))


def frequencies(a):
    return np.stack([(a==q).mean(axis=-1) for q in (-1,0,1)],axis=-1)


def paired(z,e):
    """Do not break the contemporaneous correlation of the two depths."""
    quant=np.quantile(e,[.05,.95],axis=0)
    probs={c:[] for c in CUTS}
    for start in range(0,len(z),128):
        v=z[start:start+128,None,:]+e[None,:,:]
        for c in CUTS:
            probs[c].append(frequencies(label(v,c)))
    return {c:np.concatenate(lst) for c,lst in probs.items()},z+quant[:,None,:]


def score_unit(info,p,at,y,probs,ranges,rows,reliability):
    valid=np.isfinite(y).all(1)
    ahead=at-info["issue"]
    lo,hi=ranges
    x=y[valid]
    a,b=lo[valid],hi[valid]
    iscore=b-a+20.*(np.maximum(a-x,0)+np.maximum(x-b,0))
    for cut,vec in probs.items():
        target=label(x,cut)
        assert np.array_equal(target,codes(x,cut))
        obs=np.eye(3)[target+1]
        f=vec[valid]
        assert np.isfinite(f).all() and f.min()>=0 and abs(f.sum(1)-1).max()<1e-10
        loss=((f-obs)**2).sum(axis=1)
        choice=np.argmax(f,axis=1)-1
        # Prefer no warning in the event of any tie for first place.
        choice[(f==f.max(1)[:,None]).sum(1)>1]=0
        known=target!=0
        def by_time(mask):
            return loss[mask[valid]].mean() if mask[valid].sum()>=.8*mask.sum() else np.nan
        rows.append(dict(**info,method=p,cut=cut,n=len(f),actual=known.sum(),
                         hits=((choice==target)&known).sum(),
                         false=((choice!=target)&(choice!=0)).sum(),
                         wrong=((choice==-target)&known).sum(),
                         probability=(1-f[:,1]).mean(),brier=loss.mean(),
                         first5=by_time(ahead<5*1440),day14=by_time(ahead>=13*1440),
                         interval=iscore.mean(),width=(b-a).mean(),coverage=((x>=a)&(x<=b)).mean(),
                         both=(((x>=a)&(x<=b)).all(1)).mean(),below=(x<a).mean(),above=(x>b).mean()))
        if cut==.02:
            chance=1.-f[:,1]
            group=np.searchsorted([.01,.025,.05,.1,.2,.4,.6,.8,.95],chance,side="right")
            for k in np.unique(group):
                pick=group==k
                reliability.append(dict(**info,method=p,bin=k,n=pick.sum(),events=known[pick].sum(),
                                        expected=chance[pick].sum()))


def features(v,t):
    # Derivatives are evaluated on the model schedule, including at gaps
    # in the verifying series. Only the predictions enter the neighbour search.
    u=v[:,:,0]
    return np.column_stack([u,v[:,:,1].mean(1),np.gradient(u.mean(1),t)*12])


def evaluate(group,site,start,h,raw,sealed,model,results,reliability,physical):
    t=h[0]
    x=profile(h,"primary")
    y=profile(raw,"primary")
    at=raw[0]
    ok=np.isfinite(x).all((1,2))
    valid=np.isfinite(y).all((1,2))
    train=t<start-7*1440
    assert t.max()<start<=at.min() and at.max()<start+14*1440
    assert min((ok&train).sum()/21,(ok&~train).sum()/7,valid.sum()/14)>=192
    s=np.isfinite(x[~train]).all((1,2))
    a,_=vector.prediction(t[train],x[train],t[~train],BASES)
    z,outside=model(t,x,at,BASES+["cap","soften"])
    original,_=vector.prediction(t,x,at,BASES)
    for key in BASES:
        np.testing.assert_allclose(z[key],original[key],atol=1e-10,rtol=0.)
        if sealed:
            np.testing.assert_allclose(z[key],sealed[key],atol=1e-10,rtol=0.)
    common=dict(group=group,site=site,issue=start,history=ok.sum(),week=s.sum())
    def run(name,probs,ranges):
        score_unit(common,name,at,y[:,:,0],probs,ranges,results,reliability)
    def ensemble(name,draws):
        p={cut:frequencies(label(draws,cut)) for cut in CUTS}
        run(name,p,np.quantile(draws,[.05,.95],axis=1))
    shape=(len(at),ok.sum(),2)
    hx=x[ok,:,0]
    run("history",{c:np.broadcast_to(frequencies(label(hx,c)),(len(at),3)) for c in CUTS},
        np.broadcast_to(np.quantile(hx,[.05,.95],axis=0)[:,None,:],(2,len(at),2)))
    assert len(at)==shape[0]
    ensemble("never",np.zeros((len(at),1,2)))
    if ok[-1]:
        z["hold"]=np.broadcast_to(x[-1],y.shape)
        ensemble("hold",z["hold"][:,None,:,0])
    for key in BASES:
        r=x[~train][s,:,0]-a[key][s,:,0]
        p=z[key][:,:,0]
        ensemble(key,p[:,None,:])
        run(key+"_week",*paired(p,r))
        pre=features(a[key],t[~train])[s]
        span=pre.std(0,ddof=1)
        assert span.min()>0
        after=features(z[key],at)
        _,idx=cKDTree(pre/span).query(after/span,k=int(np.ceil(np.sqrt(len(pre)))))
        ensemble(key+"_local",p[:,None,:]+r[idx])
        ensemble(key+"_analog",x[~train][s,:,0][idx])
    for key in BASES+["cap","soften"]+(["hold"] if "hold" in z else []):
        err=z[key]-y
        axial=err[:,:,0]
        final=valid&(at>=start+13*1440)
        d=(at-start)//1440
        bias=np.full_like(axial,np.nan)
        for n in np.unique(d[valid]):
            when=valid&(d==n)
            bias[when]=axial[when].mean(0)
        physical.append(dict(**common,method=key,n=valid.sum(),outside=(valid&outside).sum(),
                             axial=rms(axial[valid]),vector=rms(err[valid])*np.sqrt(2.),
                             day14=rms(axial[final]) if final.sum()>=192 else np.nan,
                             within=rms(axial[valid&~outside]),
                             beyond=rms(axial[valid&outside]) if (valid&outside).any() else np.nan,
                             daily_mean=rms(bias[valid]),remaining=rms((axial-bias)[valid])))
        assert abs(physical[-1]["axial"]**2-physical[-1]["daily_mean"]**2-
                   physical[-1]["remaining"]**2)<1.e-10


def summarise(frame,ref,baseline,target):
    fields=[]
    for group,g in frame.groupby("group"):
        base=g[g.method==ref].set_index("site")[target]
        for method,d in g.groupby("method"):
            metric=d[target].to_numpy()/base.loc[d.site].to_numpy()-1
            row=dict(group=group,method=method,sites=len(d),wins=(metric< -1.e-9).sum(),
                     losses5=(metric>.05).sum(),largest=100*metric.max())
            for code in baseline:
                row[code]=d[code].mean()
            if "actual" in d:
                for code in ["actual","hits","false","wrong"]:
                    row[code]=d[code].sum()
            fields.append(row)
    return pd.DataFrame(fields)


def main():
    model=law()
    events,bins,axial=[],[],[]
    with chdir(OLD):
        for sample in series():
            print(sample[1],flush=True)
            evaluate(*sample,model,events,bins,axial)
    d=pd.DataFrame(events)
    r=pd.DataFrame(bins)
    u=pd.DataFrame(axial)
    f=d[d.cut==.02]
    assert u.site.nunique()==30 and not d.duplicated(["site","method","cut"]).any()
    ref=pd.read_csv(OLD/"extra-scores.csv").query('method in ["spin","joint","interact"]')
    table=u.set_index(["site","method"]).loc[ref.set_index(["site","method"]).index]
    np.testing.assert_allclose(table.axial,ref.rmse,rtol=1e-8)
    frame=summarise(f,"history",["brier","first5","day14","coverage","below","width","interval"],"brier")
    skill=summarise(u,"joint",["axial","vector","day14","daily_mean","remaining"],"axial")
    pooled=r.groupby(["group","method","bin"],as_index=False)[["n","events","expected"]].sum()
    for name,data in [("envelope",u),("velocity",skill),("event",d),("uncertainty",frame),
                      ("reliability",r),("pooled",pooled)]:
        data.to_csv(name+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
