"""Causal uncertainty hindcasts using simultaneous two-depth forecast errors."""
import numpy as np
import pandas as pd
from profiles import cases, half, valid, N, DAY, code, events
from vector import prediction


def draws(z,e,c):
    table=[]
    independent=[]
    for i in range(0,len(z),96):
        a=z[i:i+96,None]+e[None,:,:]
        samples=code(a,c)
        table.append(np.stack([(samples==s).mean(1) for s in (-1,0,1)],1))
        pos=(a>=c).mean(1)
        neg=(a<=-c).mean(1)
        down=neg[:,0]*pos[:,1]
        up=pos[:,0]*neg[:,1]
        independent.append(np.stack([down,1.-down-up,up],1))
    return np.concatenate(table),np.concatenate(independent)


def check(meta,y,lo,hi,ok,c,p,name,rows):
    assert p.min()>=-1.e-13 and abs(p.sum(1)-1).max()<1.e-12
    a=code(y,c)
    guess=p.argmax(1)-1
    guess[(p==p.max(1)[:,None]).sum(1)>1]=0
    loss=((p-np.eye(3)[a+1])**2).sum(1)
    for label,start,end in (("two_weeks",0,14),("first_five",0,5),("day14",13,14)):
        sel=ok&(np.arange(len(y))>=start*DAY)&(np.arange(len(y))<end*DAY)
        if sel.sum()<.8*(end-start)*DAY:
            continue
        r=dict(**meta,span=label,cm=round(c*100),method=name,n=sel.sum(),
               brier=loss[sel].mean(),expected=(1.-p[sel,1]).sum(),**events(a[sel],guess[sel]))
        if lo is not None:
            inside=(y>=lo)&(y<=hi)
            penalty=hi-lo+20*(np.maximum(lo-y,0)+np.maximum(y-hi,0))
            r.update(coverage=inside[sel].mean(),joint_range=inside[sel].all(1).mean(),
                     width=(hi-lo)[sel].mean(),interval=penalty[sel].mean())
        rows.append(r)


def main():
    inventory=[]
    rows=[]
    for site,month,t,v in cases():
        x=half(v[:N])
        y=half(v[N:])[:,:,0]
        ok=valid(v[N:])
        j=21*DAY
        meta=dict(site=site,month=month)
        week=valid(x[j:])
        sufficient=week.sum()>=.8*7*DAY and valid(x[:j]).sum()>=.8*j
        inventory.append(dict(**meta,initial=valid(x[:j]).sum(),residual=week.sum(),
                              actual=ok.sum(),used=sufficient))
        if not sufficient:
            continue
        f,_=prediction(t[:j],x[:j],t[j:N],["joint","spin"])
        q,_=prediction(t[:N],x,t[N:],["joint","spin"])
        h=x[valid(x),:,0]
        for c in (.01,.02,.04):
            prior=code(h,c)
            base=np.broadcast_to([(prior==k).mean() for k in (-1,0,1)],(len(y),3))
            for name,p in (("history",base),("never",np.broadcast_to([0.,1.,0.],base.shape))):
                check(meta,y,None,None,ok,c,p,name,rows)
            for k in ("joint","spin"):
                e=(x[j:,:,0]-f[k][:,:,0])[week]
                z=q[k][:,:,0]
                pp,ind=draws(z,e,c)
                lo,hi=np.quantile(e,[.05,.95],axis=0)[:,None,:]+z
                check(meta,y,lo,hi,ok,c,pp,k+"_paired",rows)
                check(meta,y,None,None,ok,c,ind,k+"_independent",rows)
                check(meta,y,None,None,ok,c,np.eye(3)[code(z,c)+1],k,rows)
    pd.DataFrame(inventory).to_csv("support.csv",index=False)
    d=pd.DataFrame(rows)
    d.to_csv("chance.csv",index=False)
    print(len(inventory),d.query('span=="two_weeks" and method=="history" and cm==2').n.sum())


if __name__=="__main__":
    main()
