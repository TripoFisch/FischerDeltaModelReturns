"""Independent drain removals for four neighborhoods plus all remaining ports."""
from chemistry import direct, rt, solve, initialize, qd, replace, sha, OLD, HERE, group
from collections import defaultdict
import heapq
import json
import numpy as np
import sys


LABELS=("bacon","middle","grant","discovery","other")


def distances(adj,seeds):
    scores={}
    queue=list(seeds)
    heapq.heapify(queue)
    while queue:
        cost,node=heapq.heappop(queue)
        if node in scores:continue
        scores[node]=cost
        for nxt,d in adj[node]:
            if nxt not in scores:
                heapq.heappush(queue,(cost+d,nxt))
    return scores


def partition(g,obs,codes):
    net=g.net
    adj=defaultdict(list)
    for a,b,d in zip(net.up,net.down,net.length,strict=True):
        assert d>0.
        adj[a].append((b,d))
        adj[b].append((a,d))
    def ends(site):
        _,j,x,*_=obs[codes.index(site)]
        assert 0<=x<=net.length[j]
        return [(x,net.up[j]),(net.length[j]-x,net.down[j])]
    starts=dict(bacon=ends("OBI"),middle=ends("MDM"),
                grant=ends("DGL")+ends("GLE")+ends("GLC"),
                discovery=[(0,g.node_ids.index(197))])
    paths={k:distances(adj,v) for k,v in starts.items()}
    result={}
    for j,k in enumerate(g.qext_names):
        if group(k)!="drains":continue
        if g.qext_pool[j]:
            result[k]=dict(label="other",pool=True)
            continue
        index=g.qext_at[j]
        node=g.node_ids[index]
        ds={u:dist.get(index) for u,dist in paths.items()}
        pairs=sorted((d,u) for u,d in ds.items() if d is not None)
        choice="other"
        if pairs and pairs[0][0]<=10000 and (len(pairs)==1 or pairs[1][0]-pairs[0][0]>1e-8):
            choice=pairs[0][1]
        result[k]=dict(label=choice,node=node,named=k=="dicu_drain_"+str(node),distances=ds)
    return result


def run(c,arms):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    parts=partition(g,obs,codes)
    p=g.pool_names.index("discovery_bay")
    assert 197 in [g.node_ids[j] for j,k in zip(g.net.open_node,g.net.open_pool) if k==p]
    endpoints=[g.node_ids[j] for j,k in zip(g.net.open_node,g.net.open_pool) if k==p]
    geom=dict(case=c,parts=parts,pool_nodes=endpoints,pool=g.pool_names[p])
    (HERE/(c+"-paths.json")).write_text(json.dumps(geom,allow_nan=False,
                    separators=(",",":"),default=lambda a:a.item())+"\n")
    obs=obs+[("Discovery Bay model","pool",p,"pool_mean")]
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    with np.load(rt.HERE/(c+"-margin.npz")) as o:
        base,t=o["y"],o["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as o:
        actual,hold=o["actual"],o["hold"]
        np.testing.assert_array_equal(o["t"],t)
    prior=json.loads((OLD/"loading-records.json").read_bytes())[c]
    for a in arms:
        assert a in ("control","all",*LABELS)
        ports=[k for k,b in parts.items() if a=="all" or b["label"]==a]
        conc=src.conc.copy()
        for k in ports:
            if k in conc:conc[k]=np.zeros_like(conc[k])
        source=replace(src,conc=conc)
        rr,y,_,b=qd.run(w,source,g,i,last,obs,every=3,start=solve.snapshot(tr))
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/b["mass_start"]
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        db=y[:,-1]
        y=y[:,:len(codes)]
        if a=="control":np.testing.assert_array_equal(base,y)
        if a=="all":assert sha(y.tobytes())==prior["drains"]["run"]
        q=[j for j,k in enumerate(g.qext_names) if k in ports]
        f=np.maximum(w.qext[i+1:last+1,q].astype(float),0.)
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={},
                  ports=len(ports),drained_m3=f.sum()*g.dt,pool={"minimum":db.min(),"mean":db.mean()})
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
        (HERE/(c+"-route-"+a+".json")).write_text(json.dumps(meta,
                    default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n")
        print(c,a,len(ports),round(float(db.mean()),3),residual,flush=True)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:] or ["control",*LABELS,"all"])
