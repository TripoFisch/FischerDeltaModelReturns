"""Recompute paired residual probabilities for alternate instrument supports."""
from contextlib import chdir
import pandas as pd
import numpy as np
from reliability import OLD, series, vector, label, frequencies


def estimate(h,raw,issue,view):
    if view=="inner" and h[1].shape[1]<7:
        return
    angle={"plus":10,"minus":-10}.get(view,0)
    x,y=[vector.readings(a[1],a[2],view=="inner",angle) for a in (h,raw)]
    good=np.isfinite(x).all((1,2))
    take=h[0]<issue-7*1440
    ok=np.isfinite(y).all((1,2))
    if min((good&take).sum()/21,(good&~take).sum()/7,ok.sum()/14)<192:
        return
    b,_=vector.prediction(h[0][take],x[take],h[0][~take],["spin"])
    base,_=vector.prediction(h[0],x,raw[0],["spin"])
    r=(x[~take,:,0]-b["spin"][:,:,0])[good[~take]]
    pred=base["spin"][:,:,0]
    rates=frequencies(label(x[good,:,0],.02))
    a=pred[:,0,None]+r[None,:,0]
    c=pred[:,1,None]+r[None,:,1]
    positive=((a>=.02)&(c<=-.02)).mean(1)
    negative=((a<=-.02)&(c>=.02)).mean(1)
    p=np.column_stack([negative,1-positive-negative,positive])
    assert p.min()>=-1.e-12
    u,v=pred+np.quantile(r,[.05,.95],axis=0)[:,None,:]
    return dict(ok=ok,y=y[:,:,0],prob=p,rate=rates,point=np.eye(3)[label(pred,.02)+1],lo=u,hi=v)


def compare(data,ok):
    y=data["y"][ok]
    target=np.eye(3)[label(y,.02)+1]
    def loss(x):
        return ((x-target)**2).sum(1).mean()
    return dict(n=ok.sum(),history=loss(data["rate"]),sharp=loss(data["point"][ok]),
                paired=loss(data["prob"][ok]),coverage=((data["lo"][ok]<=y)&(y<=data["hi"][ok])).mean())


def main():
    rows,failed=[],[]
    with chdir(OLD):
        for group,site,start,h,raw,_ in series():
            print(site,flush=True)
            primary=estimate(h,raw,start,"primary")
            assert primary
            for name in ["primary","plus","minus","inner"]:
                other=primary if name=="primary" else estimate(h,raw,start,name)
                meta=dict(group=group,site=site,campaign=site[:5],support=name)
                if not other or (ok:=primary["ok"]&other["ok"]).sum()<192*14:
                    failed.append(meta)
                    continue
                for view,data in [("reference",primary),("changed",other)]:
                    rows.append(dict(**meta,view=view,**compare(data,ok)))
    frame=pd.DataFrame(rows)
    ref=pd.read_csv("event.csv").query('method=="spin_week" and cut==.02').set_index("site")
    d=frame.query('support=="primary" and view=="reference"').set_index("site")
    np.testing.assert_allclose(d.paired,ref.loc[d.index].brier,rtol=1.e-8)
    values=[]
    for name,data in frame.groupby("support"):
        fresh=data[data.view=="changed"]
        for code in sorted(fresh.campaign.unique()):
            g=fresh[fresh.campaign!=code]
            values.append(dict(support=name,excluded=code,sites=len(g),paired=g.paired.mean(),
                               history=g.history.mean(),sharp=g.sharp.mean(),coverage=g.coverage.mean()))
    frame.to_csv("heading.csv",index=False,float_format="%.10g")
    pd.DataFrame(failed,columns=["group","site","campaign","support"]).to_csv("heading-missing.csv",index=False)
    pd.DataFrame(values).to_csv("heading-blocked.csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
