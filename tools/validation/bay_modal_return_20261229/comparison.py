"""Retain dropped instruments, launch or campaign omissions and adverse cases."""
import numpy as np
import pandas as pd


def comparisons(d,ctrl,items):
    results=[]
    for group,part in d.groupby("dataset"):
        for kind,tag,a in slices(part):
            b=a[a.method==ctrl].set_index(["site","month"])
            for k,q in a.groupby("method"):
                ref=b.loc[q.set_index(["site","month"]).index]
                assert np.array_equal(q.samples.values,ref.samples.values)
                r=dict(dataset=group,subset=kind,removed=tag,method=k,n=len(q),
                       samples=q.samples.sum(),hits=q.signed_hits.sum(),false=q.signed_false.sum(),
                       gain=q.signed_hits.sum()-ref.signed_hits.sum(),
                       added=q.signed_false.sum()-ref.signed_false.sum())
                for f in items:
                    x=q[f].values
                    y=ref[f].values
                    mask=np.isfinite(x)&np.isfinite(y)
                    r[f]=x[mask].mean() if mask.any() else np.nan
                    r[f+"_n"]=int(mask.sum())
                    r[f+"_difference"]=(x-y)[mask].mean() if mask.any() else np.nan
                ratio=q.rmse.values/ref.rmse.values
                r.update(loss5=(ratio>1.05).sum(),wins=(ratio<1.-1.e-9).sum(),
                         worst=(ratio.max()-1.)*100.)
                for side in ("flood","ebb"):
                    f=side+"_penalty"
                    n=q[side+"_n"].values
                    assert np.array_equal(n,ref[side+"_n"].values)
                    if n.sum()>0:
                        r[f]=np.nansum(q[f].values*n)/n.sum()
                        r[f+"_difference"]=r[f]-np.nansum(ref[f].values*n)/n.sum()
                results.append(r)
    return pd.DataFrame(results)


def slices(d):
    yield "all","none",d
    for field in ("campaign","site"):
        for key in sorted(d[field].unique()):
            a=d[d[field]!=key]
            if len(a):
                yield field,key,a
            if field=="site":
                yield "only",key,d[d[field]==key]


def ranks(d):
    rows=[]
    for (group,c),part in d.groupby(["dataset","cm"]):
        for kind,tag,a in slices(part):
            b=a[a.method=="joint"].set_index(["site","month"])
            for k,q in a.groupby("method"):
                ref=b.loc[q.set_index(["site","month"]).index]
                assert np.array_equal(q.n.values,ref.n.values)
                diff=q.retained.values-ref.retained.values
                rows.append(dict(dataset=group,cm=c,subset=kind,removed=tag,method=k,
                                 n=q.n.sum(),actual=q.actual.sum(),issued=q.issued.sum(),
                                 retained=q.retained.sum(),unmatched=(diff!=0).sum(),
                                 hits=q.hits.sum(),false=q.false.sum(),
                                 gain=q.hits.sum()-ref.hits.sum(),added=q.false.sum()-ref.false.sum()))
    return pd.DataFrame(rows)


def main():
    fields=["rmse","vector","first5","first5_vector","final","final_vector"]
    for name,k in (("hybrid","joint"),("background","interact")):
        d=pd.read_csv(name+".csv")
        comparisons(d,k,fields).to_csv(name+"-check.csv",index=False,float_format="%.10g")
    ranks(pd.read_csv("rank.csv")).to_csv("rank-check.csv",index=False)


if __name__=="__main__":
    main()
