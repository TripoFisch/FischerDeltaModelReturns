"""Apply signed storage to the frozen gauge masks in bay_island_return_20261229/island.py."""
from chemistry import direct, rt, solve, initialize, qd, sha, OLD, HERE
import json
import numpy as np
import sys
from moving_side import ARMS, partition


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
    for s,k in (("DGL",205),("GLC",213),("GLE",206)):
        assert g.channel_ids[obs[codes.index(s)][1]]==k
    m0=tr.mass()
    for a in arms:
        start=solve.snapshot(tr)
        mobile,step,finish=partition(w,g,start,i,last,a,p)
        rr,y,end,b=qd.run(mobile,src,g,i,last,obs,every=3,start=start,tally=None,assimilate=step)
        notes,mixed=finish()
        a0=sum(z["initial_mass"] for z in notes.values())
        a1=sum(z["final_mass"] for z in notes.values())
        assert b.get("assimilated",0.)==0
        b["mass_start"]+=a0
        b["mass_end"]+=a1
        b["unaccounted"]+=a1-a0
        assert abs(b["mass_start"]/m0-1)<1.e-12
        assert all(np.isfinite(v).all() and v.min()>=0 for v in [end.c,end.cp,*end.cb])
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/b["mass_start"]
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        db=y[:,-1]
        y=y[:,:len(codes)]
        if a=="control":np.testing.assert_array_equal(base,y)
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={},
                  audit=notes,pool={"combined":mixed.mean(),"minimum":db.min(),"mean":db.mean()})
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
                reference=base[ok,j]
                z=y[ok,j]
                def rms(v):return np.sqrt(np.mean((v-m)**2))
                record.update(bias=(reference-m).mean(),shift=(z-reference).mean(),prior=rms(reference),after=rms(z),
                              hold=rms(hold[j]) if np.isfinite(hold[j]) else None)
        (HERE/(c+"-exchange-"+a+".json")).write_text(json.dumps(meta,
                    default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n")
        print(c,a,len(notes),round(float(db.mean()),3),residual,flush=True)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:] or list(ARMS))
