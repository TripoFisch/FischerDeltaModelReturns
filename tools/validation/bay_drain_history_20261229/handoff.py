"""Repeat the handoff once the new water solver has taken its initial step."""
from bridge import (
    BANDS,
    BEFORE,
    HERE,
    cells,
    direct,
    json,
    mass,
    np,
    outputs,
    qd,
    sha,
    source,
    sys,
    topology,
)


def handover(c,f,tag):
    old=BEFORE[c]
    st,obs,codes=direct(old)
    w,src,g,i,last,_,clock=st[:7]
    prefix=c+"-early-"+tag
    original=json.loads((HERE/(prefix+".json")).read_bytes())
    assert mass(original["budget"])<1e-6
    assert original["topology"]==topology(g,obs)
    with np.load(HERE/(prefix+".npz"),allow_pickle=False) as p:
        saved={k:p[k] for k in p.files}
    assert {k:sha(v.tobytes()) for k,v in saved.items()}==original["cells"]
    j=i+8*288
    assert clock[j]==original["end"]
    tr=qd.Transport(g.net,w.volume[j],w.pool_volume[j],0.,"tvd-van-leer",
                    basin_volume=[b[j] for b in w.basin_volume])
    cc,vv=cells(tr)
    for ix,(x,v) in enumerate(zip(cc,vv,strict=True)):
        x[:]=saved["c"+str(ix)]
        v[:]=saved["v"+str(ix)]
    assert abs(tr.mass()-original["budget"]["mass_end"])<1e-8*tr.mass()
    rr,y,tr,bud=qd.run(w,source(src,g,last),g,j,j+f,obs,every=1,start=tr)
    assert y.min()>=0 and np.isfinite(y).all() and clock[rr[-1]]==original["end"]+300*f
    cc,vv=cells(tr)
    return original,[z.copy() for z in cc],[z.copy() for z in vv],bud


def main(f,c="nov02",tag="rivers"):
    assert f in (1,3)
    assert (c,tag) in {("nov02","rivers"),("nov02","drains"),("oct18","rivers")}
    first,cc,vv,overlap=handover(c,f,tag)
    st,obs,codes=direct(c)
    w,src,g,i,last,_,clock=st[:7]
    assert first["topology"]==topology(g,obs) and clock[f]==first["end"]+300*f
    tr=qd.Transport(g.net,w.volume[f],w.pool_volume[f],0.,"tvd-van-leer",
                    basin_volume=[b[f] for b in w.basin_volume])
    x,y=cells(tr)
    expected=0.
    for v,z,old,vol in zip(y,x,cc,vv,strict=True):
        pool=np.minimum(v,vol)
        z[:]=np.divide(old*pool,v,out=np.zeros_like(v),where=v>0)
        expected+=(old*pool).sum()
    assert abs(tr.mass()-expected)<1e-9*expected
    discard=1.-tr.mass()/overlap["mass_end"]
    def imbalance(k):
        # Oriented endpoints of channels, external returns and pool exchanges.
        # Report any difference at interior nodes, excluding stage boundaries.
        net=g.net
        q=w.flow[k].astype(float)
        ex=~g.qext_pool
        def collect(nodes,values):return np.bincount(nodes,values,minlength=net.nodes)
        residual=(collect(net.down,q[:,1])-collect(net.up,q[:,0])
               +collect(g.qext_at[ex],w.qext[k,ex].astype(float))
               -collect(net.open_node,w.opening_flow[k].astype(float)))
        for basin,flow in zip(net.basins,w.basin_flow,strict=True):
            inflow=flow[k,len(basin.face_a):].astype(float)
            residual-=collect(basin.bank_node,inflow)
        residual[np.asarray(net.is_boundary,dtype=bool)]=0
        return float(abs(residual).max())
    # After the first 5 minutes, return to the unchanged quarter-hour clock.
    rr,y,tr,end=qd.run(w,source(src,g,last),g,f,last,obs,every=1,start=tr)
    keep=(rr>i)&((rr-i)%3==0)
    ref=json.loads((HERE/(c+"-linked-"+tag+"-common.json")).read_bytes())
    assert sha(clock[rr[keep]].tobytes())==ref["times"]
    h=(clock[rr]-clock[i])/3600
    result=dict(overlap=overlap,last=end,tag=tag,steps=f,discard=discard,
                start=clock[f],minimum=y.min(),maximum=y.max(),times=ref["times"],
                columns=codes,flow_mismatch=[imbalance(k) for k in (1,2,3,4)],
                passed=bool(max(mass(overlap),mass(end))<1e-6 and abs(discard)<.05 and y.min()>=0),
                errors=[mass(overlap),mass(end)],scores={})
    for band,(lo,hi) in BANDS.items():
        k=keep&(h>lo)&(h<=hi)
        result["scores"][band]=dict(n=int(k.sum()),mean=y[k].mean(0).tolist())
    if (c,tag)!=("nov02","rivers"):result["case"]=c
    outputs("handoff-"+str(f)+("" if (c,tag)==("nov02","rivers") else "-"+c+"-"+tag),result)
    print(f,discard,result["errors"],result["passed"],result["flow_mismatch"],flush=True)


if __name__=="__main__":main(int(sys.argv[1]),*sys.argv[2:])
