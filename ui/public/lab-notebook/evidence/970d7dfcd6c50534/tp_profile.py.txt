"""Capture station gradients on an unchanged seven-cell transport replay."""
from unittest.mock import patch
import sys
import json

import numpy as np
import tp_switch as ts
import chadbourne_identify as ci
from marsh import HERE,MC,sha,save

FRESH={"psame":(False,None),"ptwin":(True,None)}


def known(c,twin):
    if c=="oct03":return "ptwin" if twin else "psame"
    return "pbranch" if twin else "pbase"


def main(c,arm):
    assert arm in ("pbase","pbranch",*FRESH)
    assert arm in (known(c,False),known(c,True))
    prior=ci.breach.qd.run
    state={}
    labels={}
    def instrument(*args,**kw):
        if len(args)<6 or not args[5] or not hasattr(args[0],"flow"):
            return prior(*args,**kw)
        w,src,g,i,b,points=args[:6]
        j=g.channel_ids.index(185)
        assert points[-1][0]=="185 cell" and points[-2][0]=="185 head"
        n=g.net.n[j]
        dx=g.net.length[j]/n
        assert n==7
        extra=[("185 interior %d"%k,j,dx*(k+.5),"channel_cell") for k in range(1,n)]
        r,y,tr,receipt=prior(*args[:5],[*points,*extra],*args[6:],**kw)
        assert r[0]==i+3 and r[-1]==b
        t0,t1=ts.clock(c)
        t=np.arange(t0+900,t1+1,900)
        assert len(t)==len(r) and np.all(np.diff(r)==3)
        state.update(t=t,section=y[:,-n-1:],upflow=w.flow[r,j,0],vol=w.volume[r,j])
        labels.update(cells=n,period=900,dx=dx,record_start=r[0],record_end=r[-1],dispersion=g.net.dispersion[j])
        return r,y[:,:-len(extra)],tr,receipt
    with (patch.dict(ts.POLICY,FRESH),patch.object(ci.breach.qd,"run",instrument)):
        ts.run(c,arm)
    proof=ts.trace(c,arm)
    assert proof["valid"]
    if c=="oct03":
        original="pbase" if arm=="psame" else "pbranch"
        with ts.repeat(c,original) as old,ts.repeat(c,arm) as now:
            for key in now.files:
                np.testing.assert_array_equal(old[key],now[key])
        labels.update(identical=original)
    with ts.repeat(c,arm) as controls:
        np.testing.assert_array_equal(controls["ec"][:,1:],state["section"][:,:2])
    file=MC/(c+"-"+arm+"-profile.npz")
    np.savez(file,**state)
    labels.update(sha256=sha(file),q_nonzero=int((state["upflow"]!=0).sum()))
    proof.update(profiles=labels)
    save(c+"-"+arm+"-trace.json",proof)
    print(c,arm,labels)


if __name__=="__main__":main(*sys.argv[1:])
