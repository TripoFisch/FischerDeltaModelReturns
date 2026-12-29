"""Trace the previous seven-to-fourteen-day window over the shared water clock."""
from source_tag import BANDS, HERE, direct, sha, qd, group
from dataclasses import replace
import numpy as np
import json
import sys

BEFORE={"nov02":"oct18","oct18":"oct03","sep03":"aug19"}
GROUPS=("rivers","drains","incoming")


def outputs(prefix,d):
    (HERE/(prefix+".json")).write_text(json.dumps(d,separators=(",",":"),
        allow_nan=False,default=lambda v:v.item())+"\n")


def source(src,g,n,k=None):
    zero=np.zeros(n+1)
    one=np.ones(n+1)
    selected={"rivers":{"sac","vernalis"},"drains":{"drains"},None:set(),
              "incoming":{"sac","vernalis","drains","remainder"}}[k]
    return replace(src,conc={j:one if group(j) in selected else zero for j in g.qext_names},
                   boundary={j:one if k=="incoming" else zero for j in src.boundary})


def topology(g,obs):
    pieces=[g.channel_ids,g.pool_names,g.node_ids,g.net.up.tolist(),g.net.down.tolist(),
            g.net.n.tolist(),g.net.length.tolist(),g.net.dx.tolist(),g.dt,
            [b.cells for b in g.net.basins],obs]
    return sha(json.dumps(pieces,default=lambda v:v.item()).encode())


def mass(b):
    e=abs(b["unaccounted"])/max(1.,b["in"],b["mass_start"])
    # Retain failed residuals visibly in the published ledger. Never score a failure.
    assert np.isfinite(e)
    return e


def cells(tr):
    return [tr.c,tr.cp,*tr.cb],[tr.v,tr.vp,*tr.vb]


def early(c,groups):
    old=BEFORE[c]
    st,obs,codes=direct(old)
    w,src,g,i,last,_,clock=st[:7]
    a=i+288
    b=i+8*288
    assert clock[b]-clock[a]==604800 and b<=last
    for k in groups:
        prefix=c+"-early-"+k
        rr,y,tr,bud=qd.run(w,source(src,g,last,k),g,a,b,obs,every=3)
        assert clock[rr[-1]]==clock[b] and np.isfinite(y).all() and y.min()>=0
        cc,vv=cells(tr)
        assert all(np.isfinite(z).all() and z.min()>=0 for z in cc+vv)
        cols={s+str(j):x for s,part in zip(("c","v"),(cc,vv)) for j,x in enumerate(part)}
        digest={n:sha(v.tobytes()) for n,v in cols.items()}
        np.savez(HERE/(prefix+".npz"),**cols)
        outputs(prefix,dict(earlier=old,later=c,tag=k,budget=bud,topology=topology(g,obs),
                cells=digest,minimum=y.min(),maximum=y.max(),residual=mass(bud),
                start=clock[a],end=clock[b],water=sha(w.flow.tobytes()),names=codes))
        print(prefix,mass(bud),flush=True)


def later(c,groupname,arms):
    prefix=c+"-early-"+groupname
    evidence=json.loads((HERE/(prefix+".json")).read_bytes())
    st,obs,codes=direct(c)
    w,src,g,i,last,_,clock=st[:7]
    assert evidence["topology"]==topology(g,obs) and codes==evidence["names"]
    assert evidence["end"]==clock[0] and evidence["start"]==clock[i]-1209600
    assert clock[i]-clock[0]==604800
    with np.load(HERE/(prefix+".npz"),allow_pickle=False) as p:
        old={k:p[k] for k in p.files}
    assert {k:sha(v.tobytes()) for k,v in old.items()}==evidence["cells"]
    for arm in arms:
        assert arm in ("common","upper","empty")
        tr=qd.Transport(g.net,w.volume[0],w.pool_volume[0],0.,"tvd-van-leer",
                        basin_volume=[b[0] for b in w.basin_volume])
        cc,vv=cells(tr)
        assert len(old)==len(cc)*2
        before=volume=mismatch=expected=0.
        for j,(x,v) in enumerate(zip(cc,vv,strict=True)):
            oc,ov=old["c"+str(j)],old["v"+str(j)]
            assert x.shape==v.shape==oc.shape==ov.shape
            before+=float((oc*ov).sum())
            volume+=float(ov.sum())
            mismatch+=float(np.abs(ov-v).sum())
            overlap=np.minimum(v,ov) if arm=="common" else np.where(ov>0,v,0.)
            if arm!="empty":
                x[:]=np.divide(oc*overlap,v,out=np.zeros_like(v),where=v>0)
                expected+=(oc*overlap).sum()
        assert abs(tr.mass()-expected)<1e-9*max(before,1)
        assert abs(before-evidence["budget"]["mass_end"])<1e-9*max(before,1)
        change=(tr.mass()-before)/before
        if arm=="common":assert change<1e-9
        rr,y,_,bud=qd.run(w,source(src,g,last),g,0,last,obs,every=3,start=tr)
        h=(clock[rr]-clock[i])/3600
        assert np.isfinite(y).all() and abs(bud["mass_start"]-expected)<1e-9*max(before,1)
        if arm=="empty":assert y.max()==0
        scores={}
        for band,(lo,hi) in BANDS.items():
            sel=(h>lo)&(h<=hi)
            scores[band]=dict(n=int(sel.sum()),mean=y[sel].mean(0).tolist())
        name=c+"-linked-"+groupname+"-"+arm
        outputs(name,dict(later=c,tag=groupname,arm=arm,columns=codes,minimum=y.min(),maximum=y.max(),
                accepted=bool(mass(bud)<1e-6 and mass(evidence["budget"])<1e-6 and y.min()>=0),
                volume=volume,mismatch=mismatch/volume,change=change,residual=mass(bud),budget=bud,
                receipt=sha(w.flow.tobytes()),scores=scores,times=sha(clock[rr[h>0]].tobytes()),
                output=sha(y.tobytes()),issue=clock[i],start=clock[0],end=clock[last]))
        print(name,change,mass(bud),flush=True)


if __name__=="__main__":
    mode,c,*args=sys.argv[1:]
    if mode=="early":early(c,args)
    if mode=="later":later(c,args[0],args[1:])
