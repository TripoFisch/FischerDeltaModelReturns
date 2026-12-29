"""A volume-conserving sloping-bank test on the surveyed Delta network."""
import csv
from dataclasses import replace
from functools import partial
import os
from pathlib import Path
import sys

import numpy as np

ARMS = ["banks_1","banks_2","banks_3"]
EXCLUDED = {"205","206","213","297"}


def survey(path, name):
    assert name in ARMS
    selected={}
    with path.open() as handle:
        for r in csv.DictReader(handle):
            uid=r["channel"]
            if uid in EXCLUDED or r["supported"]!="True":
                continue
            assert r["active"]=="True"
            f=float(r["limited" if name=="banks_1" else "median"])
            assert 0<=f<=1
            if f>0:
                selected[uid]=dict(low=float(r["low"]),widening=f,
                                   fraction=f if name=="banks_3" else f/(2.-f))
    assert selected
    return selected


def move(v,x,mass,before,after):
    """Displace the change in bank volume. Each entry is one transport cell."""
    original=v*x+mass
    rise=np.maximum(after-before,0.)
    fall=np.maximum(before-after,0.)
    fraction=fall/np.where(before>0,before,1.)
    returned=mass*fraction
    mass+=rise*x-returned
    mobile=v+fall
    retreat=fall>0
    x[retreat]=((v*x+returned)/mobile)[retreat]
    v[:]=mobile-rise
    assert x.min()>=0 and mass.min()>=0 and v.min()>0
    return np.max(abs(v*x+mass-original))


def partition(w,g,tr,i,last,name,pool,table):
    selected=survey(table,name)
    ix={str(uid):j for j,uid in enumerate(g.channel_ids)}
    assert len(ix)==len(g.channel_ids)
    indices=np.asarray([ix[k] for k in selected])
    n=g.net.n[indices].astype(int)
    reach=np.repeat(np.arange(len(n)),n)
    first=g.net.first[indices]
    cells=np.concatenate([np.arange(s,s+c) for s,c in zip(first,n,strict=True)])
    assert len(np.unique(cells))==len(cells)
    v=w.volume.astype(float)
    active=replace(w,volume=v)
    total=v[i:last+1,indices].copy()
    toe=np.asarray([row["low"] for row in selected.values()])
    np.testing.assert_allclose(toe,v[i-299:i+1,indices].min(0),atol=1.e-6,rtol=1.e-12)
    ratio=np.asarray([row["fraction"] for row in selected.values()])
    held=np.maximum(total-toe,0.)*ratio
    assert (total>held).all()
    v[i,indices]-=held[0]
    v[i+1:last+1,indices]-=held[:-1]
    assert v[i:last+1,indices].min()>0.
    per=held/n
    tr.v[cells]-=per[0,reach]
    mass=per[0,reach]*tr.c[cells]
    assert tr.v[cells].min()>0 and mass.min()>=0
    stats=dict(initial_mass=mass.sum(),water_error=0.,transfer_error=0.,
               cells=len(cells),geometry=selected,maximum=held.sum(1).max(),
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


if __name__=="__main__":
    import motion
    for case in sys.argv[1:]:
        source=Path(os.environ["VAL"])/"bay_reaches_20261229"/(case+"-replacement.csv")
        motion.partition=partial(partition,table=source)
        motion.run(case,ARMS)
