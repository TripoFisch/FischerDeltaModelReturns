"""Diagnostics using the original trajectory. No model values are changed."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import os
import sys
import numpy as np

from motion import direct, rt, sha
from strip_depth import calculate
from eligible import inventory

VAL=Path(os.environ["VAL"])
POINTS=VAL/"bay_reaches_20261229/analogue-points.csv"
PREVIOUS=VAL/"bay_bank_excursion_20261229/exchange-records.json"
CASES="nov02 oct03 nov19 sep03 oct18 aug19".split()


def split(first,second,x,y):
    # x,y are predictions and first,second are actual readings.
    first,second,x,y=(np.asarray(v,dtype=float) for v in (first,second,x,y))
    a=x-first
    b=y-second
    common=.5*(a+b)
    delta=.5*(a-b)
    half=.005*(abs(first)+abs(second))
    c=np.dot(common,common)
    d=np.dot(delta,delta)
    assert np.isclose(c+d,.5*(np.dot(a,a)+np.dot(b,b)),rtol=1.e-12)
    return dict(n=len(x),shared=c,difference=d,shared_low=sum(np.maximum(abs(common)-half,0.)**2),
                difference_high=sum((abs(delta)+half)**2),
                observed=sum((second-first)**2),modeled=sum((y-x)**2))


def crossing(speed,face,length,j,sign):
    # Work backward in five-minute intervals. The arrival is at end of step j.
    # Require a consistent sign across the paired reaches, including both faces
    # at the junction for the step in which the water traverses node 171.
    k=j
    order=(1,0) if sign>0 else (0,1)
    available=300.
    share=None
    for pos in order:
        remaining=length[pos]
        while remaining>0.:
            if k<0 or speed[k,0]*sign<=0 or speed[k,1]*sign<=0:
                return None
            rate=speed[k,pos]*sign
            dt=remaining/rate
            if dt<=available:
                available-=dt
                remaining=0.
                if share is None:
                    if face[k,0]*sign<=0 or face[k,1]*sign<=0:
                        return None
                    third=max(face[k,2],0.)
                    incoming=(face[k,0] if sign>0 else -face[k,1])
                    share=third/(third+incoming)
            else:
                remaining-=rate*available
                k-=1
                available=300.
    return (k*300.+available,share)


def diagnostic(c):
    st,obs,codes=direct(c)
    w,_,grid,i,last,_,clock=st[:7]
    with np.load(rt.HERE/(c+"-margin.npz")) as z:
        forecast,t=z["y"],z["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as z:
        observations=z["actual"]
        np.testing.assert_array_equal(z["t"],t)
    check=json.loads(PREVIOUS.read_bytes())[c]["control"]
    for key,data in (("base",forecast),("observed",observations),("water",w.flow),("times",t)):
        assert check[key]==sha(data.tobytes())
    elapsed=t-clock[i]
    assert np.min(elapsed)>0 and np.all(np.diff(elapsed)==900)
    assert elapsed[-1]==clock[last]-clock[i]
    shifts={}
    for a,b in (("ORX","DGL"),("DGL","GLE"),("GLE","GLC")):
        pair=[codes.index(a),codes.index(b)]
        actual=observations[:,pair]
        model=forecast[:,pair]
        ok=np.isfinite(actual).all(axis=1)
        shifts[a+"_"+b]=split(actual[ok,0],actual[ok,1],model[ok,0],model[ok,1])
    columns=[codes.index(x) for x in ("DGL","GLE")]
    reaches=[205,206,204]
    slots=[grid.channel_ids.index(uid) for uid in reaches]
    assert slots[:2]==[obs[z][1] for z in columns]
    net=grid.net
    node=net.down[slots[0]]
    assert node==net.up[slots[1]]==net.down[slots[2]] and int(grid.node_ids[node])==171
    incident=np.flatnonzero((net.up==node)|(net.down==node))
    assert set(incident)==set(slots)
    with POINTS.open() as f:
        distances={int(r["channel"]):float(r["distance"]) for r in csv.DictReader(f)
                   if r["case"]==c and r["node"]=="171" and r["channel"] in ("205","206")}
    length=[distances[uid] for uid in (205,206)]
    np.testing.assert_allclose(length,[684.276,475.1832],rtol=0.,atol=.001)
    _,shapes=inventory(c,VAL)
    profiles=calculate(c,w,grid,i,shapes)
    q=w.flow[i+1:last+1,slots,:].astype(float)
    face=np.column_stack([q[:,0,1],q[:,1,0],q[:,2,1]])
    v=w.volume[i+1:last+1,slots[:2]].astype(float)
    speed=q[:,:2].mean(axis=2)*net.length[slots[:2]]/v
    p=np.column_stack([np.interp(v[:,j],*profiles[uid][:2]) for j,uid in enumerate([205,206])])
    fast=speed/(1.-p)
    tally=Counter()
    arrivals=defaultdict(list)
    for b,time in enumerate(elapsed):
        j=int(time//300)-1
        if not np.isfinite(observations[b,columns]).all():
            tally["missing_pair"]+=1
            continue
        sign=1 if speed[j,0]>0 else -1
        source,target=columns if sign==1 else columns[::-1]
        trips=[crossing(s,face,length,j,sign) for s in (speed,fast)]
        if any(vv is None for vv in trips):
            tally["unsupported_motion"]+=1
            continue
        idx=[b]
        for departure,share in trips:
            idx.extend([np.searchsorted(elapsed,departure,"right")-1,np.searchsorted(elapsed,departure)])
        if min(idx)<0 or max(idx)>b or not np.isfinite(observations[idx,source]).all():
            tally["missing_departure"]+=1
            continue
        direction="toward_DGL" if sign<0 else "toward_GLE"
        category=direction+("_competing" if trips[0][1]>0 else "_alone")
        tally["used"]+=1
        row=dict(xs=forecast[idx,source].astype(float),ys=forecast[b,target],
                 a=observations[idx,source].astype(float),b=observations[b,target],
                 times=[time-tt[0] for tt in trips],shares=[tt[1] for tt in trips])
        arrivals[category].append(row)
    assert sum(tally.values())==len(elapsed)
    result={}
    for key,values in arrivals.items():
        data={k:np.asarray([y[k] for y in values],dtype=float) for k in values[0]}
        contrasts={mode:split(data["a"][:,j],data["b"],data["xs"][:,j],data["ys"])
                   for j,mode in enumerate(("same","prior","next","faster_prior","faster_next"))}
        result[key]=dict(n=len(values),seconds=data["times"].sum(0).tolist(),
                         share=data["shares"].sum(0).tolist(),contrast=contrasts)
    return dict(same=shifts,counts=tally,groups=result,total=len(elapsed),
                inputs={key:check[key] for key in ("base","observed","water","times")})


def bench():
    u=np.full((100,2),1.)
    face=np.column_stack([u,np.zeros(len(u))])
    dist=[300.,600.]
    assert crossing(u,face,dist,9,1)==(2100.,0.)
    face[:,2]=3.
    assert crossing(u,face,dist,9,1)==(2100.,.75)
    assert crossing(-u,-face,dist,9,-1)==(2100.,0.)
    u[8,0]=-1.
    assert crossing(u,face,dist,9,1) is None
    x=np.array([30.,40.])
    assert split(x,x,x+3.,x+3.)["difference"]==0.
    assert split(x,x,x+3.,x-3.)["shared"]==0.


if __name__=="__main__":
    bench()
    for case in sys.argv[1:] or CASES:
        row=diagnostic(case)
        print(case,row["counts"],flush=True)
        Path(case+"-crossing.json").write_text(
            json.dumps(row,allow_nan=False,default=lambda x:x.item(),separators=(",",":"))+"\n")
