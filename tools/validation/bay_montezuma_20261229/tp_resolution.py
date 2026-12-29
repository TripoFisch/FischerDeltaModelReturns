"""Recompute 185 transport on nested first-cell sizes, preserving each parent mass."""
from dataclasses import replace
from pathlib import Path as Path
import json
import sys
import time

import numpy as np

import chadbourne_transport as ct
from fdmr_plugins.transport import COURANT,MAX_SUBSTEPS
from marsh import HERE,MC,CASES,clock,sha,save
from node197_geometry import normalize
from tp_operator import projections

RATIO={"tjbase":1,"tj2":2,"tj5":5,"tj10":10}


def departure(w,j,g,transport):
    n=g.net.n[j]
    dx=g.net.length[j]/n
    u,d=w.flow[1:,j].astype(float).T
    v=w.volume[:,j].astype(float)/n
    volume=np.minimum(v[1:],v[:-1])
    assert np.min(volume)>0.
    q=u[:,None]+(d-u)[:,None]*np.arange(1,n)/n
    adv=np.maximum(-np.column_stack([u,q]),0.)+np.maximum(np.column_stack([q,d]),0.)
    ex=g.net.dispersion[j]*abs(q)/dx if transport.diffusion!="implicit" else np.zeros_like(q)
    net=adv.copy()
    net[:,1:]+=ex
    net[:,:-1]+=ex
    r=300./volume
    advective=adv.max(axis=1)*r
    total=net.max(axis=1)*r
    required=np.maximum(1,np.ceil(total/COURANT))
    return dict(advection=advective.max(),transport=total.max(),peak=required.max(),
               routine=np.median(required),over_limit=np.sum(required>=MAX_SUBSTEPS))


"""Apply the unmodified restart logic to matching, sliced cell target lengths."""
import inspect
from unittest.mock import patch
from fdmr_plugins.transport import salt_restart


def vector_weights():
    old="0, [], [], net.cell_length)"
    text=inspect.getsource(salt_restart._weights)
    assert text.count(old)==1
    text=text.replace(old,"0, [], [], (net.cell_length[indices] if np.ndim(net.cell_length) else net.cell_length))")
    functions={}
    exec(compile(text,"<sliced-cell-targets>","exec"),vars(salt_restart),functions)
    return functions["_weights"]


def run(c,a):
    start=time.perf_counter()
    f=RATIO[a]
    key=c+"-"+a
    assert c in CASES and not (HERE/(key+"-trace.json")).exists()
    if f!=1:
        base=json.loads((HERE/(c+"-tjbase-trace.json")).read_bytes())
        assert base["valid"] and base["control_ok"]
    st,_=ct.gate_cases.historical(c)
    w,src,g,i,end,stamp,times,pred,test,_,past=st
    assert (times[i],times[end])==clock(c)
    obs=ct.breach.stations("river",c,g,pred,test)+[next(x for x in pred if x[0]==ct.breach.HOL)]
    obs.extend(x for x in pred if x[1:] not in [s[1:] for s in obs])
    obs=[ct.breach.sample_in_arm(g,x) for x in obs]
    j=g.channel_ids.index(185)
    ix=next(x for x,v in enumerate(obs) if v[0]==ct.TP)
    assert obs[ix][1]==j and g.net.n[j]==7
    dx,locations=projections()
    np.testing.assert_allclose(locations["legacy"],obs[ix][2])
    np.testing.assert_allclose(dx,g.net.length[j]/7)
    lengths=np.full(len(g.channel_ids),float(g.net.cell_length))
    # Subdivide the actual 7-cell grid, independent of the nominal rounded target.
    lengths[j]=dx/f
    revised=replace(g.net,cell_length=lengths)
    expected=g.net.n.copy()
    expected[j]*=f
    np.testing.assert_array_equal(revised.n,expected)
    h=MC/(c+"-nbase-history.npz")
    receipt=json.loads((HERE/(c+"-nbase-trace.json")).read_bytes())
    assert receipt["valid"] and receipt["history"]==sha(h)
    q={"case":c,"arm":a,"factor":f,"dx_m":dx/f,"history":sha(h),
       "start":int(times[i]),"end":int(times[end])}
    original_cells=g.net.channel_of==j
    with np.load(h) as image:
        np.testing.assert_array_equal(w.flow[:,j,:],image["tp_flow"])
        np.testing.assert_array_equal(w.volume[:,j],image["tp_volume"])
        multiples=np.where(original_cells,f,1)
        original={k:image[k] for k in ("startc","startv","startcn","startcp")}
        new=original.copy()
        new["startc"]=np.repeat(original["startc"],multiples)
        new["startv"]=np.repeat(original["startv"]/multiples,multiples)
        g=replace(g,net=revised)
        tr=ct.initial(c,w,g,stamp,new,None,q)
    sl=slice(g.net.first[j],g.net.last[j]+1)
    before=original["startc"][original_cells]*original["startv"][original_cells]
    after=(tr.c[sl]*tr.v[sl]).reshape(7,f).sum(axis=1)
    q["parent_mass_error"]=np.sum(abs(after-before))/max(before.sum(),1.)
    q["courant"]=departure(w,j,g,tr)
    assert q["courant"]["over_limit"]==0 and q["parent_mass_error"]<=1.e-12
    points=[("west "+n,g.channel_ids.index(ch),x) for n,ch,x in ct.western_freeze.points()]
    extra=[(label,j,x) for label,x in locations.items()]
    extra.extend([("first_cell",j,0.,"channel_cell"),("junction",j,0.,"junction")])
    earlier=np.full((301,len(g.channel_ids)),np.nan)
    minimum=float("inf")
    def see(a,v,*unused):
        nonlocal minimum
        if i-300<=a<=i:earlier[a-i+300]=ct.breach.means(v)
        for values in (v.c,v.cn,v.cp):
            assert np.isfinite(values).all()
            minimum=min(minimum,values.min())
    def state():
        return dict(mass=tr.mass(),channel=tr.c[sl]@tr.v[sl],first=tr.c[sl][0],
                      junction=tr.cn[g.net.up[j]])
    q["initial"]=state()
    _,_,tr,warm=ct.breach.qd.run(w,src,g,0,i,[],every=end+1,start=tr,tally=see)
    assert np.isfinite(earlier).all()
    q["warm"]=state()
    with patch.object(salt_restart,"_weights",vector_weights()):
        ct.breach.initialize(ct.breach.western.CFG,g,w,tr,i,times[i-300:i+1],earlier,pred,past)
    q["update"]=state()
    rr,y,tr,d=ct.breach.qd.run(w,src,g,i,end,[*obs,*points,*extra],every=3,start=tr,tally=see)
    q["final"]=state()
    y,west,p=np.split(y,[len(obs),len(obs)+len(points)],axis=1)
    np.testing.assert_array_equal(y[:,ix],p[:,0])
    with np.load(MC/(c+"-nbase.npz")) as ref,np.load(MC/(c+"-nbase-checks.npz")) as checks:
        np.testing.assert_array_equal(times[rr],ref["t"])
        diff=np.abs(y-ref["y"])
        exterior=np.abs(west-checks["ec"])
    peak=max(diff.max(),exterior.max())
    peak_other=np.delete(diff,ix,axis=1).max()
    output=MC/(key+".npz")
    np.savez_compressed(output,t=times[rr],y=y,p=p,west=west)
    salt=abs(d["unaccounted"]/d["mass_start"])
    spin=abs(warm["unaccounted"]/warm["mass_start"])
    q.update(steps=tr.substeps,minimum=minimum,peak=peak,elsewhere=peak_other,western=exterior.max(),
        control_ok=bool(f==1 and peak<=1.e-5),clock=sha(output),target=ix,
        names=[x[0] for x in extra],warm_salt=spin,salt=salt,runtime=time.perf_counter()-start,
        valid=bool(salt<=1.e-6 and spin<=1.e-6 and minimum>=0 and tr.substeps<MAX_SUBSTEPS))
    save(key+"-trace.json",normalize(q))
    print(c,a,q["valid"],peak,peak_other,minimum,q["courant"],tr.substeps)
    assert q["valid"] and (f>1 or q["control_ok"])


if __name__=="__main__":run(*sys.argv[1:])
