"""Run the preregistered curvature and gate interactions in isolated Sturgeon water."""
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
import hashlib
import json
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.flooded import ground

import breach
import gate_cases
import gate_scores as gs
from gate_audit import topology
from pressure_cases import island, budget
from marsh import CASES, HERE, MC, GATE, RADIAL, clock, package, save, sha
from season_cases import settings, current
from turning_costs import TRIALS

# Configuration is (turn rule, explicit ground, post-issue gate settings).
COMBINED={
    "turnledger":("bend",False,"mode"),
    "turnsummer":("bend",False,"shutdown"),
    "turnreport":("bend",False,"reported"),
    "landledger":(None,True,"mode"),
    "fullledger":("bend",True,"mode"),
    "fullland":("bend",True,"base"),
    "closure":("bend",False,"closure"),
}
OPTIONS={**COMBINED,**{k:(k,False,"base") for k in TRIALS}}


def radial(c,key,t,series):
    if key in ("base","mode"):
        return gs.schedule(c,key,t,series)
    if key=="closure":
        indices,a=gs.schedule(c,"base",t,series)
        b=a[:,0]==0
        if b.any():
            status=current(c)
            a[b]=[status,.667,.667 if status==1 else 0.]
        return indices,a
    return settings(c,key,t,series)


def signature(values):
    return hashlib.sha256(np.ascontiguousarray(values,dtype="<f8").tobytes()).hexdigest()


def declare():
    out={}
    for c in CASES:
        t=np.arange(*clock(c),300)+300
        _,x=topology(c,t)
        table,rows={},{}
        def register(arm,use,land,setting):
            _,tx=radial(c,setting,t,x)
            assert tx.shape==(len(t),3)
            sig=signature(tx)
            orig=table.setdefault((use,land,sig),arm)
            rows[arm]=dict(turn=use,storage=land,gate=setting,signature=sig,assigned=orig)
        register("base",None,False,"base")
        register("bend","bend",False,"base")
        register("rim",None,True,"base")
        for a,r in OPTIONS.items():register(a,*r)
        out[c]=rows
        print(c,[a for a in COMBINED if rows[a]["assigned"]==a])
    return out


def install():
    data=json.loads((HERE/"combination-inputs.json").read_bytes())
    assert data==declare()
    for c,rows in data.items():
        gs.ALIASES.setdefault(c,{}).update({n:r["assigned"] for n,r in rows.items()})


def trial(c,arm):
    turn,new_land,gate=OPTIONS[arm]
    expected=json.loads((HERE/"combination-inputs.json").read_bytes())[c][arm]
    assert expected["assigned"]==arm
    tick=time.perf_counter()
    issue,end=clock(c)
    name=c+"-"+arm
    original=ground.load
    sim=operate.simulate
    transport=breach.qd.run
    scratch=MC/c
    top=json.loads((HERE/"turning-costs.json").read_bytes())
    climate=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    times=[]
    extra={}
    receipt=dict(case=c,arm=arm,storage=new_land)
    if new_land:
        block,layout=island("rim")

    def restore(*args,**kwargs):
        base=original(*args,**kwargs)
        return [*base,("bradmoor",block)] if new_land else base

    def apply(net,h,method):
        check=gate_cases.unchanged(net,h,method)
        if turn is not None:
            for key,r in top.items():
                i=net.channel_ids.index(int(key))
                a,b,L,n,sec=net.channels[i]
                assert abs(L-r["length"])<1e-4 and abs(n-r["original"])<1e-6
                net.channels[i]=(a,b,L,r[turn],sec)
        return check

    def run(op,hyd,specs,first,watch=None,points=False):
        assert points and watch is None
        t=op.t0+op.dt*np.arange(len(op.ts[RADIAL[0]]))
        ix,v=radial(c,gate,t,op.ts)
        assert signature(v)==expected["signature"]
        orig=np.column_stack([op.ts[key][ix] for key in RADIAL])
        receipt.update(operation=gate,turn=turn,changes=int((orig!=v).any(axis=1).sum()))
        for j,key in enumerate(RADIAL):
            op.ts[key][ix]=v[:,j]
        loc=climate["positions_ft"]["CSE"]
        def see(j,w):
            if w.time<=issue:
                return
            z0,q0=w.at(512,7234.)
            z1,q1=w.at(513,0.)
            zn,qn=w.at(513,12967.)
            zc,_=w.at(*loc)
            gate=w.op.gate_settings(GATE)
            times.append((w.time,z0,z1,zn,q0,q1,qn,*gate[-2:],zc))
        z,q,e,pts=sim(op,hyd,specs,first,watch=see,points=points)
        [(node,values)]=hyd.stage
        np.testing.assert_array_equal(z[:,node],values)
        receipt["prescribed_equal"]=True
        if new_land:
            receipt["island"]=budget(pts.blocks[-1],layout)
            print(name,receipt["island"],flush=True)
        return z,q,e,pts

    def score(*args,**kwargs):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transport(*args,**kwargs)
        _,_,g,_,_,obs,*_=args
        labels=[x[0] for x in obs]
        j=labels.index("Montezuma Slough at Roaring River")
        assert g.channel_ids[obs[j][1]]==512
        point=("MSL other side",g.channel_ids.index(513),100*.3048)
        if new_land:
            # The caller tracks channel and pool concentration. Check the island too.
            old_tally=kwargs["tally"]
            def tally(i,q,*tail):
                v=q.cb[-1]
                assert np.isfinite(v).all() and v.min()>=0
                receipt["minimum_island_ec"]=min(receipt.get("minimum_island_ec",np.inf),float(v.min()))
                old_tally(i,q,*tail)
            kwargs["tally"]=tally
        rr,y,tr,b=transport(*args[:5],[*obs,point],*args[6:],**kwargs)
        extra.update(other=y[:,-1],msl=y[:,j],labels=labels)
        return rr,y[:,:-1],tr,b

    old_transfer=breach.driver.own_water
    def transfer(*args,**kwargs):
        data=old_transfer(*args,**kwargs)
        receipt["transfer"]=data[-1]["transport"]["transfer"]
        return data

    def review(st,w,y,labels):
        data=np.asarray(times)
        np.testing.assert_array_equal(data[:,0],np.arange(issue+300,end+1,300))
        _,_,g,i,last,*_=st
        flow=w.flow[i+1:last+1,[g.channel_ids.index(k) for k in (511,512,513)]]
        f=scratch/(name+"-monitor.npz")
        np.savez_compressed(f,stages=data,flow=flow,**extra)
        receipt["monitor_sha256"]=sha(f)
        receipt["gross_to_marsh_m3"]=300*np.maximum(flow[:,1,1].astype(float),0).sum()
        receipt["gross_to_river_m3"]=300*np.maximum(-flow[:,1,1].astype(float),0).sum()

    with (chdir(scratch),patch.object(breach,"HERE",MC),patch.object(breach,"frozen",gate_cases.historical),
          patch.object(breach.liberty_ports,"apply",apply),patch.object(ground,"load",restore),
          patch.object(operate,"simulate",run),patch.object(breach.qd,"run",score),
          patch.object(breach.driver,"own_water",transfer)):
        breach.run(package(c),c,arm,review)
    receipt["elapsed_s"]=time.perf_counter()-tick
    save(name+"-trace.json",receipt)
    print(name,receipt["elapsed_s"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="declare":
        save("combination-inputs.json",declare())
    else:
        for option in sys.argv[2:]:
            trial(sys.argv[1],option)
