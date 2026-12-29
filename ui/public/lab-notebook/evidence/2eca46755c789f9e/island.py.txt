"""Compare individual sources and independently registered chemistry changes."""
from chemistry import direct, rt, solve, initialize, qd, replace, sha, OLD, HERE, group
import json
import numpy as np
import sys


REMOVALS={"control":(),"first":(115,),"second":(121,),"both":(115,121)}


def run(c,arms):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    p=g.pool_names.index("discovery_bay")
    assert 197 in [g.node_ids[j] for j,k in zip(g.net.open_node,g.net.open_pool) if k==p]
    obs=obs+[("Discovery Bay model","pool",p,"pool_mean")]
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    with np.load(rt.HERE/(c+"-margin.npz")) as o:
        base,t=o["y"],o["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as o:
        actual,hold=o["actual"],o["hold"]
        np.testing.assert_array_equal(o["t"],t)
    prior=json.loads((OLD/"loading-records.json").read_bytes())[c]
    for a in arms:
        notes={}
        if a in REMOVALS:
            conc=src.conc.copy()
            ports=[]
            for node in REMOVALS[a]:
                k="dicu_drain_"+str(node)
                j=g.qext_names.index(k)
                assert g.node_ids[g.qext_at[j]]==node and not g.qext_pool[j]
                ports.append(k)
                conc[k]=np.zeros_like(conc[k])
                f=np.maximum(w.qext[i+1:last+1,j].astype(float),0.)
                z=src.conc[k][i+1:last+1]
                notes[k]=dict(volume=f.sum()*g.dt,mean=np.average(z,weights=f))
            source=replace(src,conc=conc)
        else:
            if a in ("store","bounded","observed"):
                from lag_store import change
            elif a in ("area","capacity"):
                from limits import change
            else:
                from variants import change
            source,ports,notes=change(c,a,w,src,g,i,last)
        rr,y,_,b=qd.run(w,source,g,i,last,obs,every=3,start=solve.snapshot(tr))
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/b["mass_start"]
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        db=y[:,-1]
        y=y[:,:len(codes)]
        if a=="control":np.testing.assert_array_equal(base,y)
        q=[j for j,k in enumerate(g.qext_names) if k in ports]
        f=np.maximum(w.qext[i+1:last+1,q].astype(float),0.)
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={},
                  audit=notes,ports=len(ports),drained_m3=f.sum()*g.dt,pool={"minimum":db.min(),"mean":db.mean()})
        assert all(prior["control"][k]==meta[k] for k in ("times","base","observed","water"))
        h=(t-clock[i])/3600
        for band,l,u in [("whole",0,336),("d1-2",0,48),("d3-5",48,120),
                             ("d6-10",120,240),("d11-14",240,336),("week2",168,336),("d14",312,336)]:
            out=meta["bands"][band]={}
            for j,s in enumerate(codes):
                ok=(h>l)&(h<=u)&np.isfinite(actual[:,j])
                n=int(ok.sum())
                record=out[s]=dict(n=n)
                if n<24:continue
                m=actual[ok,j]
                p=base[ok,j]
                z=y[ok,j]
                def rms(v):return np.sqrt(np.mean((v-m)**2))
                record.update(bias=(p-m).mean(),shift=(z-p).mean(),prior=rms(p),after=rms(z),
                              hold=rms(hold[j]) if np.isfinite(hold[j]) else None)
        (HERE/(c+"-trial-"+a+".json")).write_text(json.dumps(meta,
                    default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n")
        print(c,a,len(ports),round(float(db.mean()),3),residual,flush=True)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:] or list(REMOVALS))
