"""Measured-component substitutions. These are intentionally not forecasts."""
import numpy as np
import pandas as pd
from profiles import cases, valid, code, events, N, half
from vector import prediction
from current import rms


def stats(a):
    b=a.mean(1)
    c=.5*(a[:,0]-a[:,1])
    return dict(n=len(a),mean=b.mean(),spread=b.std(),mean_shear=c.mean(),rms_shear=rms(c),
                opposed=(code(a,.02)!=0).sum(),low=(abs(b)<.02).sum())


def main():
    all_rows=[]
    blocks=[]
    for site,month,t,v in cases():
        x=half(v)
        ok=valid(x)
        meta=dict(site=site,month=month)
        pred,_=prediction(t[:N],x[:N],t[N:],["interact"])
        q=pred["interact"][ok[N:],:,0]
        y=x[N:,:,0][ok[N:]]
        assert np.isfinite(y).all()
        offset=(y-q).mean(1,keepdims=True)
        for k,f in (("original",q),("observed_mean",q+offset),("observed_shear",y-offset)):
            a=code(y,.02)
            b=code(f,.02)
            all_rows.append(dict(**meta,method=k,**stats(f),error=rms(f-y),
                                 count_error=abs((a!=0).sum()-(b!=0).sum()),**events(a,b)))
        for leg,first,last in [("prior",0,N),("later",N,len(t))]:
            for start in [None,*range(first,last,100)]:
                lo=first if start is None else start
                hi=last if start is None else min(start+100,last)
                w=ok[lo:hi]
                rec=dict(**meta,period=leg,offset=(lo-N),length=hi-lo,
                         block="all" if start is None else (lo-first)//100)
                if w.sum():
                    rec.update(stats(x[lo:hi,:,0][w]))
                else:
                    rec.update(n=0)
                blocks.append(rec)
    d=pd.DataFrame(all_rows)
    a=d[d.method=="original"].set_index(["site","month"])
    b=pd.read_csv("current.csv").query('view=="original" and method=="interact"').set_index(["site","month"])
    np.testing.assert_allclose(a.error,b.loc[a.index].rmse,rtol=1.e-9)
    assert (a.hits==b.loc[a.index].signed_hits).all()
    d.to_csv("attribution.csv",index=False)
    pd.DataFrame(blocks).to_csv("episode.csv",index=False)
    cols=["mean","spread","rms_shear","low","opposed","actual","hits","false","count_error","error"]
    print(d.query('month=="2021-12"').set_index(["site","method"])[cols].round(4).to_string())
    print(pd.DataFrame(blocks).query('month=="2021-12" and block=="all"').round(4).to_string(index=False))
    print(d.groupby("method")[["hits","false","count_error"]].sum())
    for k in ["count_error","false"]:
        v=d.pivot(index=["site","month"],columns="method",values=k)
        print(k,(v.observed_mean<v.observed_shear).sum(),(v.observed_mean>v.observed_shear).sum())


if __name__=="__main__":
    main()
