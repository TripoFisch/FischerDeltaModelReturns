"""Historical sensitivity to return flow. No observed levels enter the dynamics."""
import inspect
import json
import sys
from unittest.mock import patch
import numpy as np

from marsh import HERE,MC,clock,sha,save
from tp_switch import operate,ci
import tp_switch as ts

POLICY={"intref":0.,"intfull":1.,"inthalf":.5}
GATE="tom_paine_sl"


def read(f):
    return json.loads((HERE/f).read_bytes())


def trial(c,a):
    issue,finish=clock(c)
    allow=read("tp-intake-pressure.json")[c]
    assert c in ("nov02","nov19") or allow["admitted"]
    if a!="intref":assert ts.trace(c,"intref")["intake"]["identical"]
    new=POLICY[a]
    levels=[]
    history=[]
    tpi=read("tp-hydro-shapes.json")["station"]["TPI"]["axes"]["194"]["chainage_m"]
    original=operate.Operated.gate_settings

    def delivered(op,name):
        values=original(op,name)
        if name.lower()!=GATE:return values
        assert len(values)==9 and values[4]==6 and values[7]==0. and values[8]==1.
        when=op.rules.model.time
        if when>issue:values[7]=values[8]*new
        history.append((when,values))
        return values

    def monitor(w):
        v151,q151=w.at(185,0.)
        pin,qpin=w.at(185,19.769616011439098/.3048)
        tpi1,discharge=w.at(194,w.length(194))
        tpi2,_=w.at(194,tpi/.3048)
        tps,_=w.at(183,0.)
        levels.append([w.time,v151,pin,tpi1,tpi2,tps,discharge*.3048**3])

    source=inspect.getsource(ts.run)
    assert source.count("            watch(j,w)")==1
    out={}
    exec(compile(source.replace("            watch(j,w)","            _monitor(w)\n            watch(j,w)"),
           "<capture-structure>","exec"),dict(ts.run.__globals__,_monitor=monitor),out)
    with (patch.object(operate.Operated,"gate_settings",delivered),
          patch.dict(ts.POLICY,{a:(False,None)})):
        out["run"](c,a)
    key=c+"-"+a
    receipt=ts.trace(c,a)
    assert receipt["valid"] and receipt["prescribed_equal"] and receipt["minimum"]>=0
    t=np.arange(ts.trace(c,"nbase")["parameters"]["start"],finish+1,300)
    y=np.asarray(levels)
    tm=np.asarray([v[0] for v in history])
    settings=np.array([v[1] for v in history],float)
    np.testing.assert_array_equal(t,tm)
    np.testing.assert_array_equal(t,y[:,0])
    np.testing.assert_array_equal(settings[:,7],new*(t>issue))
    assert np.isfinite(y).all()
    ref="nbase" if a=="intref" else "intref"
    with ts.repeat(c,a) as d,ts.repeat(c,ref) as actual:
        np.testing.assert_array_equal(d["times"],t)
        cut=t<=issue if a!="intref" else t>0
        for k in ("levels","raw","applied","configured"):
            np.testing.assert_array_equal(d[k][cut],actual[k][cut])
        np.testing.assert_array_equal(y[:,1],d["levels"][:,0])
        changed=np.sum((d["applied"]!=actual["applied"]).any(axis=1))
    if a=="intref":
        for suffix in ("","-operations","-history","-checks"):
            with np.load(MC/(key+suffix+".npz")) as p,np.load(MC/(c+"-nbase"+suffix+".npz")) as refdata:
                assert p.files==refdata.files
                for name in p.files:np.testing.assert_array_equal(p[name],refdata[name])
    else:
        baseline=MC/(c+"-intref-intake.npz")
        assert sha(baseline)==ts.trace(c,"intref")["intake"]["archive"]
        with np.load(baseline) as d:
            np.testing.assert_array_equal(y[cut],d["levels"][cut])
            m=settings.copy()
            m[:,7]=0
            np.testing.assert_array_equal(m,d["settings"])
    archive=MC/(key+"-intake.npz")
    np.savez_compressed(archive,levels=y,settings=settings)
    updates=t>issue
    q=y[updates,-1]
    q0=y[np.flatnonzero(updates)-1,-1]
    v=300*(.6*q+.4*q0)
    # The center-weighted proxy is valid only on unsplit steps.
    invalid=sum(i>receipt["issue"] for i,n in receipt["subdivided"])
    receipt["intake"]=dict(admitted=allow["admitted"],datum_stable=allow["datum_stable"],
             return_fraction=new,changed=changed,identical=a=="intref",first=int(t[updates][0]),
             warm_identity=int(np.sum(t<=issue)),archive=sha(archive),
             fields=["utc","head_ft","TPP_ft","TPI_end_ft","TPI_at_ft","TPS_ft","q194_m3s"],
             reversals=int(np.sum((q[1:]*q[:-1])<0)),negative=int(np.sum(q< -1e-8)),
             positive=int(np.sum(q>1e-8)),q_max=q.max(),q_min=q.min(),parts=invalid,
             inward_m3=None if invalid else -v[v<0].sum(),return_m3=None if invalid else v[v>0].sum())
    save(key+"-trace.json",receipt)
    print(key,receipt["intake"])


if __name__=="__main__":trial(*sys.argv[1:])
