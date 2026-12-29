"""Integrate excess cross-section area using the archived waterline curve."""
import hashlib
import json
from dataclasses import replace
from functools import partial
import os
from pathlib import Path
import sys
import numpy as np

import motion
from admittance import package, readnet, area_at
from bank_wedge import move
from bank_response import partition as basic
from eligible import ARMS, inventory, select

ROOT=Path(os.environ["VAL"])


def integrate(width,increment):
    assert np.isfinite(width).all() and width.min()>0 and increment>0
    rate=np.maximum(0.,1-width[0]/width)
    return np.r_[0.,np.cumsum((rate[:-1]+rate[1:])*.5*increment)]


def curve(w,g,i,uid,survey):
    a=g.channel_ids.index(uid)
    assert survey.channel_ids[a]==uid
    length=g.net.length[a]
    v=w.volume[i-299:i+1,a].astype(float)
    volumes=np.linspace(v.min(),v.max(),257)
    target=volumes/length
    delta=volumes[1]-volumes[0]
    allsec=survey.channels[a][-1]
    heights=[]
    areas=[]
    reduced=[]
    for section in allsec:
        z=np.asarray(section[0])
        b=np.asarray(section[1])
        ab=area_at(section,z)
        if target[0]<ab.min() or target[-1]>ab.max():
            continue
        wline=np.interp(target,ab,b)
        if wline.min()<=0:
            continue
        levels=np.interp(target[[0,-1]],ab,z)
        heights.append([*levels,wline[0],wline[-1]])
        areas.append(integrate(wline,delta))
        reduced.append(integrate(wline[::2],2*delta))
    assert len(areas)>0,uid
    assert len(areas)==len(allsec) or uid==205
    med=np.median(areas,axis=0)
    least=np.min(areas,axis=0)
    coarse=np.median(reduced,axis=0)
    table=np.stack([volumes,least,med],axis=1).astype("<f8")
    assert np.diff(med).min()>=0 and np.diff(least).min()>=0
    note=dict(sections=len(allsec),used=len(areas),low=v.min(),high=v.max(),median=med[-1],
              least=least[-1],coarse=coarse[-1],maximum_gap=np.max(abs(coarse-med[::2])),
              terminal=(med[-1]-med[-2])/delta,section_medians=np.median(heights,axis=0).tolist(),
              checksum=hashlib.sha256(table.tobytes()).hexdigest())
    return (volumes,least,med),note


def amount(curve,total,name):
    x,least,typical=curve
    y=least if name=="surface_1" else typical
    v=np.interp(total,x,y,left=0.)
    if name in ("surface_3","link_2"):
        v+=np.maximum(total-x[-1],0.)*(y[-1]-y[-2])/(x[-1]-x[-2])
    return v


def setup(c,w,g,i):
    path=package(c)/("20261119T1200Z-asof" if c=="nov19" else "run")/"output/hist_fc_mss.h5"
    survey,_=readnet(path,100,4)
    rows,donors=inventory(c,ROOT)
    curves={}
    catalogue={}
    ids=set(select(rows,{},"scale_2"))|set(select(rows,{},"scale_3"))|{205}
    for uid in sorted(ids):
        curves[uid],catalogue[str(uid)]=curve(w,g,i,uid,survey)
        if uid!=205:
            assert abs(catalogue[str(uid)]["low"]-rows[uid]["low"])<1.e-6
    payload=json.dumps(catalogue,default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n"
    receipt=Path(c+"-inventory.json")
    if receipt.exists():
        assert receipt.read_bytes()==payload.encode()
    else:
        receipt.write_bytes(payload.encode())
    return rows,donors,curves,catalogue


def edge(w,g,tr,i,last,pool,name,ids,curves):
    if not ids:
        return basic(w,g,tr,i,last,"control",pool,{})
    indices=np.asarray([g.channel_ids.index(uid) for uid in ids])
    n=g.net.n[indices].astype(int)
    reach=np.repeat(np.arange(len(n)),n)
    first=g.net.first[indices]
    cells=np.concatenate([np.arange(s,s+c) for s,c in zip(first,n,strict=True)])
    assert len(np.unique(cells))==len(cells)
    v=w.volume.astype(float)
    active=replace(w,volume=v)
    total=v[i:last+1,indices].copy()
    held=np.column_stack([amount(curves[uid],total[:,a],name) for a,uid in enumerate(ids)])
    assert held.min()>=0. and (total>held).all()
    v[i,indices]-=held[0]
    v[i+1:last+1,indices]-=held[:-1]
    assert v[i:last+1,indices].min()>0.
    per=held/n
    tr.v[cells]-=per[0,reach]
    mass=per[0,reach]*tr.c[cells]
    assert tr.v[cells].min()>0 and mass.min()>=0
    stats=dict(initial_mass=mass.sum(),water_error=0.,transfer_error=0.,
               cells=len(cells),channels=ids,maximum=held.sum(1).max(),
               initial=held[0].sum(),final=held[-1].sum(),
               released=np.maximum(-np.diff(held,axis=0),0.).sum(),
               charged=np.maximum(np.diff(held,axis=0),0.).sum())
    whole=[]
    def step(r,block):
        j=r-i
        m=block.v[cells]
        x=block.c[cells]
        gap=move(m,x,mass,per[j-1,reach],per[j,reach])
        block.v[cells]=m
        block.c[cells]=x
        error=np.max(abs(np.bincount(reach,m)+held[j]-total[j]))
        stats["water_error"]=max(stats["water_error"],error)
        stats["transfer_error"]=max(stats["transfer_error"],gap)
        if j%3==0:
            whole.append(block.cp[pool])
    def finish():
        stats["final_mass"]=mass.sum()
        assert stats["water_error"]<1.e-4
        assert len(whole)==(last-i)//3
        return {"banks":stats},np.asarray(whole)
    return active,step,finish


def experiment(w,g,tr,i,last,name,pool,c,cache):
    if not cache:
        cache.extend(setup(c,w,g,i))
    rows,donors,curves,catalogue=cache
    if name=="control":
        return basic(w,g,tr,i,last,name,pool,{})
    ids=select(rows,catalogue,name)
    case=edge(w,g,tr,i,last,pool,"surface_2" if name=="link_2" else name,ids,curves)
    if name.startswith(("lagoon","link")):
        from local_water import combine
        return combine(case,g,tr,i,last,name,pool,donors,curves[205],amount)
    return case


if __name__=="__main__":
    for c in sys.argv[2:]:
        motion.partition=partial(experiment,c=c,cache=[])
        motion.run(c,["link_2"] if sys.argv[1]=="repair" else ARMS[:10] if sys.argv[1]=="remote" else ARMS[10:])
