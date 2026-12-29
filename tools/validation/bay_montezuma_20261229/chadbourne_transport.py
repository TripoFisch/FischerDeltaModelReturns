"""Split the transported water alone, or recombine a split hydraulic solution."""
import sys
import time
import json
from dataclasses import replace

import numpy as np
from fdmr_plugins.transport import Transport
from chadbourne_identify import (F,NEW,TARGET,MC,HERE,CASES,sha,save,clock,breach,
    gate_cases,western_freeze,snapshot,observe_history,record,TP)

OPTIONS={
    "jsame":(None,None),"jexact":(F,float),"jhalf":(.5,float),
    "j32":(F,np.float32),"jzero":(0.,float),"jflip":(1-F,float),
    "jjoin":(None,None),"jsplit":(F,None),
}


def extend(g,j):
    def duplicate(a):
        return np.r_[a,a[j]]
    n=g.net
    k=replace(n,up=duplicate(n.up),down=duplicate(n.down),length=duplicate(n.length),
              dispersion=duplicate(n.dispersion))
    return replace(g,net=k,channel_ids=[*g.channel_ids,NEW],lengths_ft=duplicate(g.lengths_ft))


def expand(w,g,f,precision,proof):
    j=g.channel_ids.index(TARGET)
    def parts(a):
        b=np.empty((len(a),a.shape[1]+1,*a.shape[2:]),dtype=precision)
        b[:,:-1]=a
        b[:,j]=a[:,j].astype(float)*(1-f)
        b[:,-1]=a[:,j].astype(float)*f
        return b
    v=replace(w,flow=parts(w.flow),volume=parts(w.volume))
    proof.update(flow_precision=str(v.flow.dtype),volume_precision=str(v.volume.dtype),
             peak_water=np.max(abs(v.volume[:,j].astype(float)+v.volume[:,-1]-w.volume[:,j])),
             peak_flow=np.max(abs(v.flow[:,j].astype(float)+v.flow[:,-1]-w.flow[:,j])))
    return v,extend(g,j)


def reverse(c,w,g,join,proof):
    """Use the exact native results for unrelated pools, openings and land ports."""
    j=g.channel_ids.index(TARGET)
    p=MC/(c+"-itwin-water.npz")
    assert json.loads((HERE/(c+"-itwin-trace.json")).read_bytes())["extra_water"]==sha(p)
    proof.update(extra_water=sha(p))
    with np.load(p) as z:
        data={k:z[k] for k in ("qext","pool_volume","opening_flow")}
        for key in ("basin_volume","basin_flow"):
            data[key]=[z[key+str(i)] for i in range(len(getattr(w,key)))]
        for key in ("flow","volume"):
            a=z[key]
            assert a.shape[1]==len(g.channel_ids)+1
            if join:
                b=a[:,:-1].astype(float)
                b[:,j]+=a[:,-1]
                a=b
            data[key]=a
    return replace(w,**data),g if join else extend(g,j)


def initial(c,w,g,stamp,h,f,proof):
    block=Transport(g.net,w.volume[0],w.pool_volume[0],scheme=stamp.scheme,
                    basin_volume=[v[0] for v in w.basin_volume])
    j=g.channel_ids.index(TARGET)
    k=slice(g.net.first[j],g.net.last[j]+1)
    n=len(h["startc"])
    stock=h["startc"]*h["startv"]
    def fill(v,m):
        assert np.all((v>0)|(m==0))
        return np.divide(m,v,out=np.zeros_like(m),where=v>0)
    if f is None:
        block.c[:]=fill(block.v,stock)
    else:
        m=stock.copy()
        m[k]*=1.-f
        block.c[:n]=fill(block.v[:n],m)
        block.c[n:]=fill(block.v[n:],stock[k]*f)
    block.cn[:]=h["startcn"]
    block.cp[:]=h["startcp"]
    for b,v,x in zip(g.net.basins,block.vb,block.cb):
        if np.any(v>0):
            x[v>0]=block.cn[np.unique(b.bank_node)].mean()
    proof["channel_closure"]=abs(block.v@block.c-stock.sum())/stock.sum()
    assert proof["channel_closure"]<1.e-12
    return block


def run(c,arm):
    tic=time.perf_counter()
    key=c+"-"+arm
    assert c in CASES and arm in OPTIONS and not (HERE/(key+"-trace.json")).exists()
    proof=dict(case=c,arm=arm)
    st,_=gate_cases.historical(c)
    w,src,g,i,end,stamp,times,pred,test,prior0,past=st
    assert (times[i],times[end])==clock(c)
    obs=breach.stations("river",c,g,pred,test)+[next(x for x in pred if x[0]==breach.HOL)]
    obs.extend(x for x in pred if x[1:] not in [s[1:] for s in obs])
    obs=[breach.sample_in_arm(g,x) for x in obs]
    f,precision=OPTIONS[arm]
    if precision is not None:w,g=expand(w,g,f,precision,proof)
    elif arm in ("jjoin","jsplit"):w,g=reverse(c,w,g,arm=="jjoin",proof)
    proof.update(issue=i,last=end,fraction=f)
    path=MC/(c+"-icurr-history.npz")
    proof["source"]=sha(path)
    assert json.loads((HERE/(c+"-icurr-trace.json")).read_bytes())["history"]==proof["source"]
    with np.load(path) as h:
        tr=initial(c,w,g,stamp,h,f,proof)
    hist={}
    snapshot(hist,"start",tr)
    added=[(name,g.channel_ids.index(ch),x) for name,ch,x in western_freeze.points()]
    prior=np.full((301,len(g.channel_ids)),np.nan)
    tj=next(j for name,j,x in obs if name==TP)
    tp=slice(g.net.first[tj],g.net.last[tj]+1)
    local=np.empty((end+1,g.net.n[tj]))
    local[0]=tr.c[tp]
    low=float("inf")
    def see(a,q,*_):
        nonlocal low
        if i-300<=a<=i:prior[a-i+300]=breach.means(q)
        local[a]=q.c[tp]
        for values in (q.c,q.cn,q.cp):
            assert np.isfinite(values).all()
            low=min(low,float(values.min()))
    _,_,tr,warm=breach.qd.run(w,src,g,0,i,[],every=end+1,start=tr,tally=see)
    assert np.isfinite(prior).all()
    snapshot(hist,"warm",tr)
    _init=breach.initialize(breach.western.CFG,g,w,tr,i,times[i-300:i+1],prior,pred,past)
    snapshot(hist,"updated",tr)
    rr,y,tr,b=breach.qd.run(w,src,g,i,end,[*obs,*added],every=3,start=tr,tally=see)
    snapshot(hist,"end",tr)
    hist["tp_cells"]=local
    assert np.isfinite(local).all()
    n=len(added)
    y,ec=y[:,:-n],y[:,-n:]
    observe_history(g,w,obs,i,end,hist,proof)
    record(c,key,"icurr",g,hist,proof,y,obs,None,ec)
    proof["salt"]=abs(b["unaccounted"]/b["mass_start"])
    proof["warm_salt"]=abs(warm["unaccounted"]/warm["mass_start"])
    proof["minimum"]=low
    proof["steps"]=tr.substeps
    proof["valid"]=bool(proof["salt"]<1.e-6 and low>=0 and proof["ledger"]["closure_relative"]<1.e-6)
    file=MC/(key+".npz")
    np.savez_compressed(file,y=y,t=times[rr])
    proof.update(runtime=time.perf_counter()-tic,forecast=sha(file))
    save(key+"-trace.json",proof)
    print(key,proof["valid"],proof["ec_peak"],proof["steps"],proof["differences"]["warm"],proof["runtime"])


if __name__=="__main__":run(*sys.argv[1:])
