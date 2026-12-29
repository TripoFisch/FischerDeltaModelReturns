"""Use only completed prelaunch 25-hour blocks to estimate background changes."""
import inspect
import numpy as np
import pandas as pd
import vector
from ranking import launches, velocity
from profiles import valid

WIDTH=1500


def fitted():
    src=inspect.getsource(vector.prediction)
    old="out[key]=(a+(h-a)*gain)[n:]"
    assert src.count(old)==1
    ns=vars(vector).copy()
    exec(compile(src.replace(old,"out[key]=a+(h-a)*gain"),"fitted-interaction","exec"),ns)
    return ns["prediction"]


def terms(t,x,start,step):
    # Columns are the mean and signed half-difference of the two layers.
    count=28*1440//WIDTH
    blocks=[]
    for k in range(count,0,-1):
        idx=(t>=start-k*WIDTH)&(t<start-(k-1)*WIDTH)&valid(x)
        if idx.sum()>=.8*WIDTH/step:
            a=x[idx].mean(0)
            blocks.append(np.stack([a.mean(0),(a[0]-a[1])*.5]))
        else:
            blocks.append(np.full((2,2),np.nan))
    return np.array(blocks)


def correction(history,at,meta):
    out={}
    keep=valid(history)
    pairs=keep[:-1]&keep[1:]
    last=history[-1] if keep[-1] else np.zeros((2,2))
    joint=np.zeros((2,2))
    coeff=np.zeros(2)
    supported=bool(keep[-1] and pairs.sum()>=5)
    if supported:
        def merge(a):
            return a[pairs].transpose(0,2,1).reshape(-1,2)
        a,b=merge(history[:-1]),merge(history[1:])
        den=(a*a).sum(0)
        coeff=np.clip(np.divide((a*b).sum(0),den,out=np.zeros(2),where=den>0),0.,1.)
        fit,_,rank,_=np.linalg.lstsq(a,b,rcond=None)
        if rank==2:
            joint=fit.T/max(1.,np.linalg.norm(fit,2))
        else:
            supported=False
    meta.update(blocks=keep.sum(),transitions=pairs.sum(),last=keep[-1],supported=supported,
                u=last[0,0],cross=last[0,1],shear=last[1,0],transverse=last[1,1],
                persistence=coeff[0],contrast=coeff[1],mm=joint[0,0],ms=joint[0,1],
                sm=joint[1,0],ss=joint[1,1])
    assert np.linalg.norm(joint,2)<=1.+1.e-12
    def expand(q):
        u,d=q[:,0],q[:,1]
        return np.stack([u+d,u-d],axis=1)
    z=at/WIDTH
    for name,m in [("mean",[1.,0.]),("shear",[0.,1.]),("both",[1.,1.])]:
        fixed=np.broadcast_to(np.array(m)[:,None]*last,(len(at),2,2))
        out[name]=expand(fixed)
        out["decay_"+name]=out[name]*np.exp(-z[:,None,None])
    simple=last*(coeff[None,:]**z[:,None])[:,:,None]
    series=[last]
    for i in range(int(z.max())+1):
        series.append(joint@series[-1])
    k=np.floor(z).astype(int)
    a=(z-k)[:,None,None]
    values=np.asarray(series)
    mixed=(1.-a)*values[k]+a*values[k+1]
    for name,q in [("persistence",simple),("coupled",mixed)]:
        assert np.max(np.linalg.norm(q,axis=(1,2)))<=np.linalg.norm(last)+1.e-12
        out[name]=expand(q) if supported else np.zeros_like(out["both"])
    return out


def main():
    predict=fitted()
    data=([],[],[])
    table=[]
    for dataset,site,month,step,s,t,x,at,y,_ in launches():
        meta=dict(dataset=dataset,site=site,month=month,campaign=month if dataset=="usgs" else site[:5])
        record=meta.copy()
        full,_=predict(t,x,at,["interact"])
        history=terms(t,x-full["interact"][:len(t)],s,step)
        raw=full["interact"][len(t):]
        pred=dict(interact=raw)
        for name,delta in correction(history,at-s,record).items():
            pred[name]=raw+delta
        if valid(x)[-1]:
            pred["hold"]=np.broadcast_to(x[-1],raw.shape)
        table.append(record)
        velocity(meta,step,s,at,y,pred,data)
        print(dataset,site,month,flush=True)
    assert len(table)==66
    d=pd.DataFrame(data[0])
    a=pd.read_csv("hybrid.csv").query('method=="interact"')
    cols=["dataset","site","month"]
    b=d[d.method=="interact"].set_index(cols).loc[a.set_index(cols).index]
    keys=["rmse","vector","signed_hits","signed_false","flood_penalty","ebb_penalty"]
    np.testing.assert_allclose(a[keys],b[keys],atol=1.e-10,rtol=1.e-9,equal_nan=True)
    for name,items in zip(["background","background-daily","background-signs","coefficients"],(*data,table)):
        pd.DataFrame(items).to_csv(name+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
