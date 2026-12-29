"""Separate slow predictions, signed warnings and spread. Opened cases only."""
from contextlib import chdir
import inspect
import numpy as np
import pandas as pd
from scipy.optimize import nnls
from scipy.ndimage import uniform_filter1d
from reliability import (OLD, profile, series, vector, BASES, CUTS, rms, label, frequencies,
                         score_unit, summarise)


def padded():
    # We also evaluate the final fit on a day of *earlier* known clock times.
    # The slice used for regression remains the first n training samples.
    text=inspect.getsource(vector.prediction)
    text=text.replace("t[-1]<at[0]", "t[-1]<at[1500]")
    scope=vars(vector).copy()
    exec(compile(text,"padding","exec"),scope)
    return scope["prediction"]


def forecasts(t,x,issue,predict):
    grid=np.arange(-1500,14*1440+1500)+issue
    assert t[-1]<issue and grid[1500]==issue
    p,_=predict(t,x,grid,BASES)
    a=vector.matrix(t-t[0])
    ok=np.isfinite(x).all((1,2))
    b=np.linalg.lstsq(a[ok],x[ok].reshape(-1,4),rcond=None)[0]
    p["seven"]=(vector.matrix(grid-t[0])@b).reshape(-1,2,2)
    for tag in ("spin","interact"):
        for base in ("joint","seven"):
            diff=p[tag]-p[base]
            # Mean of the continuous piecewise linear curve over 1500 minutes.
            slow=(uniform_filter1d(diff,1501,axis=0)*1501.-np.roll(diff,750,axis=0)*.5-np.roll(diff,-750,axis=0)*.5)/1500.
            p[tag+"_"+base]=p[tag]-slow
            p[tag+"_"+base+"_mean"]=p[tag]-slow.mean(1,keepdims=True)
    return {k:v[1500:-1500] for k,v in p.items() if k!="clocks"}


def include(base,sign,signal,step):
    choice=np.zeros(len(base),int)
    for start in range(0,len(base),step):
        idx=np.arange(start,min(start+step,len(base)))
        take=np.count_nonzero(base[idx])
        use=idx[np.argsort(-signal[idx],kind="stable")[:take]]
        choice[use]=sign[use]
    assert np.count_nonzero(base)==np.count_nonzero(choice)
    return choice


def forecast_rank(p,residuals):
    # Each minute is forecast. Rank each possible six-minute timetable on its
    # own complete grid, avoiding any dependence on which observations arrive.
    out={}
    for offset in range(6):
        idx=np.arange(offset,len(p["joint"]),6)
        for tag in ("spin","interact"):
            v=p[tag][idx,:,0]
            err=residuals[tag]
            for cut in CUTS:
                base=label(p["joint"][idx,:,0],cut)
                # The event requires threshold exceedances of opposite signs.
                # Count paired errors in each quadrant, without discarding signs.
                a=v[:,0,None]+err[None,:,0]
                b=v[:,1,None]+err[None,:,1]
                positive=np.count_nonzero((a>=cut)&(b<=-cut),axis=1)
                negative=np.count_nonzero((b>=cut)&(a<=-cut),axis=1)
                sign=np.where(positive==negative,np.where(v[:,0]>=v[:,1],1,-1),
                              np.where(positive>negative,1,-1))
                likely=np.maximum(positive,negative)
                for what,step in [("day",240),("full",len(v))]:
                    law=tag+"_"+what
                    q=include(base,sign,likely,step)
                    calls=out.setdefault((law,cut),np.zeros(len(p["joint"]),int))
                    calls[idx]=q
    for cut in CUTS:
        out["joint",cut]=label(p["joint"][:,:,0],cut)
    return out


def scale(rec,v,k):
    def power(w):
        signal=w.mean(1) if k=="speed" else w[:,0]-w[:,1]
        return np.column_stack([np.ones(len(w)),(signal*signal).sum(1)])
    x,err=rec
    loss=np.mean(err**2,axis=1)
    coef,_=nnls(power(x),loss)
    def sd(w):
        return np.sqrt(.5*loss.mean()+.5*(power(w)@coef))
    se=sd(v)
    b=err/sd(x)[:,None]
    lower,upper=np.quantile(b,[.05,.95],axis=0)
    y=v[:,:,0]
    probs={c:[] for c in CUTS}
    for j in range(0,len(y),128):
        a=y[j:j+128,None,:]+se[j:j+128,None,None]*b[None,:,:]
        for c in CUTS:
            probs[c].append(frequencies(label(a,c)))
    return ({c:np.concatenate(x) for c,x in probs.items()},
            (y+se[:,None]*lower,y+se[:,None]*upper),coef)


def count(y,q,cut,valid):
    actual=label(y[:,:,0],cut)
    same=(actual==q)&(q!=0)&valid
    return dict(actual=((actual!=0)&valid).sum(),hits=same.sum(),
                false=((q!=0)&~same&valid).sum(),wrong=((q!=0)&(actual==-q)&valid).sum())


def main():
    predict=padded()
    ranked,slow,spread,coef,bins=[],[],[],[],[]
    with chdir(OLD):
        for group,site,issue,h,raw,frozen in series():
            print(site,flush=True)
            t=h[0]
            x=profile(h,"primary")
            f=forecasts(t,x,issue,predict)
            a=t<issue-1440*7
            w=x[~a]
            ok=np.isfinite(w).all((1,2))
            hat,_=vector.prediction(t[a],x[a],t[~a],BASES)
            records={k:(w[ok,:,0]-hat[k][ok,:,0]) for k in ("spin","interact")}
            assert len(w[ok])>=.8*7*240 and np.isfinite(x[a]).all((1,2)).sum()>=.8*21*240
            calls=forecast_rank(f,records)

            at=raw[0]
            target=profile(raw,"primary")
            i=at-issue
            assert i.min()>=0 and i.max()<14*1440
            valid=np.isfinite(target).all((1,2))
            assert valid.sum()>=.8*14*240
            ref,_=vector.prediction(t,x,at,BASES)
            for k in BASES:
                np.testing.assert_allclose(f[k][i],ref[k],rtol=0.,atol=1.e-9)
            info=dict(group=group,site=site,issue=issue)
            for (tag,c),q in calls.items():
                ranked.append(dict(**info,method=tag,cut=c,n=valid.sum(),
                              schedule=np.count_nonzero(q),**count(target,q[i],c,valid)))
            for tag,v in f.items():
                y=v[i]
                err=y-target
                last=valid&(i>=1440*13)
                slow.append(dict(**info,method=tag,n=valid.sum(),
                            **count(target,label(y[:,:,0],.02),.02,valid),
                            axial=rms(err[valid,:,0]),vector=rms(err[valid])*np.sqrt(2.),
                            day14=rms(err[last,:,0]) if last.sum()>=192 else np.nan))
            for tag,r in records.items():
                for key in ["speed","shear"]:
                    name=tag+"_"+key
                    freq,ranges,fit=scale((hat[tag][ok],r),f[tag][i],key)
                    coef.append(dict(**info,method=name,intercept=fit[0],slope=fit[1]))
                    score_unit(info,name,at,target[:,:,0],freq,ranges,spread,bins)
    table=pd.DataFrame(slow)
    events=pd.DataFrame(spread)
    base=pd.read_csv("event.csv")
    both=pd.concat([events,base[base.method.isin(["spin_week","interact_week","history"])]])
    total=summarise(table,"joint",["axial","day14","vector"],"axial")
    proof=summarise(both[both.cut==.02],"history",["brier","first5","day14","coverage","interval"],"brier")
    for name,d in [("budget",ranked),("slow",table),("lowpass",total),("variance",coef),
                   ("scaled",events),("bins",bins),("stability",proof)]:
        pd.DataFrame(d).to_csv(name+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
