"""Matched diagnostics for the unexpected October 3 twin-channel response."""
import dataclasses
import inspect
import json
import sys
import time
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import numpy as np

from fdmr_runner import shadow as runner
from fdmr_plugins.dsm2 import operate,shadow_transport as source

import breach
import gate_cases
import western_freeze
import chadbourne_flow as branch
from chadbourne_differences import compare
from marsh import HERE,MC,CASES,clock,package,save,sha

TARGET=branch.TARGET
NEW=branch.NEW
TP="Tom Paine Slough near Pescadero"
REF=json.loads((HERE/"oct03-chtwin-trace.json").read_bytes())
F=REF["fraction"]
ARMS={
    "icurr":(None,1.e-4),"itwin":(F,1.e-4),
    "iswitch":(1-F,1.e-4),"ihalf":(.5,1.e-4),"itiny":(.002,1.e-4),
    "itight":(None,1.e-6),"itight2":(F,1.e-6),
    "ifine":(None,1.e-8),"ifine2":(F,1.e-8),
}
REFS={1.e-4:"icurr",1.e-6:"itight",1.e-8:"ifine"}


def varied(net,h,case,frac,proof):
    """Repeat the original section transformation with a fixed different share."""
    code=inspect.getsource(branch.append)
    old='    frac=south["share"]\n    assert abs(north["share"]+frac-1)<1.e-12'
    assert code.count(old)==1
    d={}
    exec(compile(code.replace(old,'    frac='+repr(frac)),"<ordered>", "exec"),vars(branch),d)
    d["append"](net,h,case,"chtwin",proof)
    assert proof["north_n"]==proof["south_n"] and proof["fraction"]==frac


def save_stats(x,z,names,issue):
    """Compare old-width arrays in slices to limit temporary memory."""
    assert x.shape==z.shape and x.shape[1]==len(names)
    extent=np.zeros(len(names))
    peak=np.zeros(len(names),int)
    first=[None]*len(names)
    for a in range(0,len(x),128):
        dif=np.abs(x[a:a+128].astype(float)-z[a:a+128])
        if dif.ndim==3:dif=dif.max(axis=-1)
        assert np.isfinite(dif).all()
        row=dif.max(axis=0)
        ix=row>extent
        peak[ix]=a+dif.argmax(axis=0)[ix]
        extent[ix]=row[ix]
        for j in np.flatnonzero(row>0):
            if first[j] is None:
                first[j]=(a+int(np.argmax(dif[:,j]>0))-issue)/12.
    order=np.argsort(-extent)
    return dict(n=len(names),changed=np.sum(extent>0),maximum=extent.max(),
         first=min((v for v in first if v is not None),default=None),
         peaks=[dict(channel=names[j],delta=extent[j],first_h=first[j],peak_h=(peak[j]-issue)/12.)
                for j in order[:6] if extent[j]>0])


def location(g,labels):
    name,j,x=next(s for s in labels if s[0]==TP)
    index=g.channel_ids[j]
    u,v=g.net.up[j],g.net.down[j]
    ext=[key for key,node,pool in zip(g.qext_names,g.qext_at,g.qext_pool)
         if not pool and node in (u,v)]
    links=[cid for cid,s,e in zip(g.channel_ids,g.net.up,g.net.down)
           if s in (u,v) or e in (u,v)]
    return dict(id=index,column=j,name=name,x_m=x,start=g.node_ids[u],end=g.node_ids[v],
             length_m=g.net.length[j],cells=g.net.n[j],neighbors=links,externals=ext)


def snapshot(hist,prefix,q):
    for what in ("c","cn","cp","v"):
        hist[prefix+what]=getattr(q,what).copy()


def observe_history(g,w,labels,issue,last,hist,proof):
    pos=location(g,labels)
    proof["tom"]=pos
    j=pos["column"]
    k=g.channel_ids.index(TARGET)
    tp=slice(g.net.first[j],g.net.last[j]+1)
    hist.update(tp_flow=w.flow[:,j].copy(),tp_volume=w.volume[:,j].copy(),
                reach_flow=w.flow[:,k].copy(),reach_volume=w.volume[:,k].copy())
    if NEW in g.channel_ids:
        hist["reach_flow"]+=w.flow[:,-1]
        hist["reach_volume"]+=w.volume[:,-1]
    links=[g.channel_ids.index(x) for x in pos["neighbors"]]
    hist.update(local_flow=w.flow[:,links],local_volume=w.volume[:,links],
               cell_columns=g.net.channel_of.copy())
    proof["initial_tp"]={p:hist[p+"c"][tp].tolist() for p in ("start","warm","updated")}
    q=hist["tp_flow"].astype(float)
    v=hist["tp_volume"].astype(float)
    proof["tom_water"]=dict(low=v.min(),high=v.max(),pos=np.sum(q[:,1]>0),neg=np.sum(q[:,1]<0),
                     peak=np.abs(q).max(),reversals=np.sum(q[1:,1]*q[:-1,1]<0),n=len(q))
    proof["ledger"]=branch.ledger(hist["reach_flow"][1:].astype(float),hist["reach_volume"].astype(float),300)
    proof["issue"]=issue
    proof["last"]=last


def review_paths(c,ref,g,hist,proof):
    path=MC/(c+"-"+ref+"-history.npz")
    issue=proof["issue"]
    if not path.exists():return
    data={}
    with np.load(path) as old:
        for k in ("start","warm","updated","end"):
            key=k+"c"
            vals=old[key]
            dif=np.abs(vals-hist[key][:len(vals)])
            channels=g.net.channel_of[:len(vals)]
            j=proof["tom"]["column"]
            ind=int(np.argmax(dif))
            data[k]=dict(delta=np.max(dif),channel=g.channel_ids[channels[ind]],
                    tp_delta=np.max(dif[channels==j]),
                    node=np.max(abs(old[k+"cn"]-hist[k+"cn"])),
                    pool=np.max(abs(old[k+"cp"]-hist[k+"cp"])))
        for k in ("local_flow","local_volume"):
            data[k]=save_stats(hist[k],old[k],proof["tom"]["neighbors"],issue)
        for k in ("reach_flow","reach_volume","tp_volume","tp_flow"):
            x,z=hist[k].astype(float),old[k].astype(float)
            scale=np.abs(z).max()
            diff=np.abs(x-z)
            idx=diff.reshape(len(x),-1).max(1)
            order=np.flatnonzero(idx>0)
            data[k]=dict(peak=idx.max(),relative=idx.max()/max(1.e-12,scale),
                  peak_h=(int(idx.argmax())-issue)/12.,
                  first_h=(order[0]-issue)/12. if len(order) else None)
    proof["relative_to"]=ref
    proof["differences"]=data


def record(c,key,ref,g,hist,proof,y,labels,own,ec):
    comparison=MC/(c+"-"+ref+".npz")
    old=western_freeze.WORK/(c+"-base-frozen.npz") if ref=="base" else MC/(c+"-"+ref+"-checks.npz")
    with np.load(comparison) as f,np.load(old) as b:
        t=f["t"]
        np.testing.assert_array_equal(t,b["t"])
        start,end=clock(c)
        assert t[0]==start+900 and t[-1]==end and np.all(np.diff(t)==900)
        names=[s[0] for s in labels]
        assert names==REF["labels"]
        proof["stations"]=compare(t,names,f["y"],y,start)
        extra=[r[0] for r in western_freeze.points()]
        proof["west"]=compare(t,extra,b["ec"],ec,start)
        if own is not None:
            proof["levels"]=compare(t,extra+["CSE"],b["own"],own,start)
        proof.update(old=sha(comparison),western=sha(old),start_utc=start,end_utc=end)
    ep=max(abs(proof[k][0]["peak_difference"]) for k in ("stations","west"))
    proof.update(ec_peak=ep,strict=ep<=1.e-5)
    if own is not None:proof["level_peak"]=abs(proof["levels"][0]["peak_difference"])
    s=MC/(key+"-checks.npz")
    np.savez(s,t=t,ec=ec,own=own if own is not None else [])
    proof["checks"]=sha(s)
    review_paths(c,ref,g,hist,proof)
    path=MC/(key+"-history.npz")
    np.savez(path,**hist)
    proof["history"]=sha(path)


def full(c,arm):
    assert c in CASES and arm in ARMS
    frac,tol=ARMS[arm]
    split=frac is not None
    key=c+"-"+arm
    ref=REFS[tol] if split else "base"
    assert not (HERE/(key+"-trace.json")).exists()
    start,end=clock(c)
    tick=time.perf_counter()
    folder=MC/c
    simulator,solver=operate.simulate,operate.solver
    transport,initialize=breach.qd.run,breach.initialize
    expand=runner.expand
    proof=dict(case=c,arm=arm,tol=tol,split=split)
    hist,extra,positions={}, {}, {}
    guide=western_freeze.points()
    cse=json.loads((HERE/(c+"-path-proof.json")).read_bytes())["positions_ft"]["CSE"]
    stage=[]
    def regrid(net,h,*args,**kw):
        result=expand(net,h,*args,**kw)
        if split:varied(net,h,c,frac,proof)
        k=net.channel_ids.index(TARGET)
        u,v,L,n,sec=net.channels[k]
        assert (net.node_ids[u],net.node_ids[v])==(390,388)
        positions.update(u=u,v=v,k=k)
        if not split:
            proof.update(geometry=dict(theta=h.theta,up=u,down=v,length=L,n=n,
                    z_initial=h.initial[1][k][0],q_initial=h.initial[1][k][1]))
        return result

    gridfn,transferfn,trial=source._solver_grid,source.transfer,breach.run
    if split:
        gridfn=branch.adapted(source._solver_grid,"    # A carried reach",
            "    disp[90477] = disp[477]\n    # A carried reach")
        transferfn=branch.adapted(source.transfer,"        if cid not in common:",
            "        if cid == 90477:\n            block.c[new]=0.0\n            continue\n        if cid not in common:")
        trial=branch.adapted(breach.run,"old.channel_ids == g.channel_ids",
            "list(old.channel_ids) + [90477] == list(g.channel_ids)")
    def initial(base,warm,g,w,joins):
        t,p=transferfn(base,warm,g,w,joins)
        if split:branch.move(t,g,frac,proof)
        snapshot(hist,"start",t)
        return t,p

    def prepare_solver(net,h,specs):
        return solver(net,h,specs,tolerance=tol)

    def observe(op,h,specs,first,watch=None,points=False):
        assert points and watch is None and op.dt==300
        labels=[(ch,x/.3048) for name,ch,x in guide]+[cse]
        imposed=np.asarray(h.stage[0][1])
        def monitor(i,w):
            if w.time>start and (w.time-start)%900==0:
                stage.append([w.time,*[w.at(*s)[0] for s in labels]])
        z,q,e,pts=simulator(op,h,specs,first,watch=monitor,points=True)
        np.testing.assert_array_equal(z[:,h.stage[0][0]],imposed)
        proof["prescribed_equal"]=True
        hist["heads"]=z[:,[positions["u"],positions["v"]]].copy()
        hist["raw"]=q[:,positions["k"]].copy()
        if split:hist["raw"]+=q[:,-1]
        proof["subdivided"]=[[step,len(parts)] for step,parts in pts.flow_parts.items()]
        print(key,"hydraulics",len(proof["subdivided"]))
        return z,q,e,pts

    def preissue(cfg,g,w,t,*args):
        snapshot(hist,"warm",t)
        result=initialize(cfg,g,w,t,*args)
        snapshot(hist,"updated",t)
        return result

    def observe_ec(*args,**kw):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transport(*args,**kw)
        g=args[2]
        extra.update(g=g)
        added=[(name,g.channel_ids.index(ch),pos) for name,ch,pos in guide]
        n=len(added)
        i,y,r,b=transport(*args[:5],[*args[5],*added],*args[6:],**kw)
        snapshot(hist,"end",r)
        extra.update(ec=y[:,-n:])
        return i,y[:,:-n],r,b

    def review(st,w,y,labels):
        prior,old,issue,last=st[0],st[2],st[3],st[4]
        g=extra["g"]
        assert w.flow.shape[1]==prior.flow.shape[1]+int(split)
        assert g.channel_ids[:len(old.channel_ids)]==old.channel_ids
        observe_history(g,w,labels,issue,last,hist,proof)
        x=np.array(stage)
        np.testing.assert_array_equal(x[:,0],np.arange(start+900,end+1,900))
        record(c,key,ref,g,hist,proof,y,labels,x[:,1:],extra["ec"])
        data={}
        for what in ("flow","volume"):
            b=getattr(prior,what)
            a=getattr(w,what)[:,:b.shape[1]]
            if split:
                a=a.copy()
                a[:,positions["k"]]+=getattr(w,what)[:,-1]
            data[what]=save_stats(a,b,old.channel_ids,issue)
            del a
        for what in ("qext","pool_volume","opening_flow"):
            a,b=getattr(w,what),getattr(prior,what)
            data[what]=save_stats(a,b,g.qext_names if what=="qext" else list(range(a.shape[1])),issue)
        proof["vs_standard"]=data
        if arm=="itwin":
            path=MC/(key+"-water.npz")
            arr={k:getattr(w,k) for k in ("flow","volume","pool_volume","opening_flow","qext")}
            for k in ("basin_volume","basin_flow"):
                arr.update({k+str(j):v for j,v in enumerate(getattr(w,k))})
            np.savez(path,**arr)
            proof["extra_water"]=sha(path)
        print(key,proof["tom"],proof["ec_peak"])

    try:
        with (chdir(folder),patch.object(runner,"expand",regrid),
            patch.object(source,"_solver_grid",gridfn),patch.object(source,"transfer",initial),
            patch.object(breach,"HERE",MC),patch.object(breach,"frozen",gate_cases.historical),
            patch.object(breach.liberty_ports,"apply",gate_cases.unchanged),
            patch.object(operate,"simulate",observe),patch.object(breach.qd,"run",observe_ec),
            patch.object(operate,"solver",prepare_solver),patch.object(breach,"initialize",preissue)):
            trial(package(c),c,arm,review)
    except Exception as error:
        proof.update(exception=type(error).__name__)
        save(key+"-interrupted.json",proof)
        raise
    receipt=MC/(key+".json")
    q=json.loads(receipt.read_bytes())
    proof.update(runtime=time.perf_counter()-tick,receipt=sha(receipt),forecast=sha(MC/(key+".npz")),
           transport=q["residual"],minimum=q["minimum"],continuity=q["water_continuity"])
    ledger=proof["ledger"]["closure_relative"]
    proof["valid"]=bool(max(ledger,q["residual"],q["water_continuity"])<1.e-6 and q["minimum"]>=0)
    save(key+"-trace.json",proof)
    print(key,proof["valid"],proof["ec_peak"],proof["level_peak"],ledger,proof["runtime"])


if __name__=="__main__":full(*sys.argv[1:])
