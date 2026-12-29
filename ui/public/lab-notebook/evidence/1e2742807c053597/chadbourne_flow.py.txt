"""Promote neither the island nor the bypass. Test a single conservative parallel flow."""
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
from marsh import HERE,MC,CASES,clock,package,save,sha,GATE
from chadbourne_section import SOURCE,scaled,inspect as inspect_sections

NEW=90477
SPLITS={"chtwin":("1.0","twin"),"chshort":("1.0","short"),"chlow":("0.5","short"),"chhigh":("1.5","short")}
PILOT=("oct03","aug19","nov02")
TARGET=477


def adapted(function,old,new):
    # The only changes are to three identity guards for the one extra
    # reach on the pinned checkout. This creates functions in memory.
    code=inspect.getsource(function)
    assert code.count(old)==1
    context={}
    exec(compile(code.replace(old,new),"<chadbourne>", "exec"),function.__globals__,context)
    return context[function.__name__]


def append(net,h,c,arm,proof):
    params=json.loads(SOURCE.read_bytes())
    assert not params["screen"]["unresolved_control"] and params["screen"]["three_level_geometry"]
    level,kind=SPLITS[arm]
    selected=params["compare"][level]["tests"][kind]
    north,south=selected["arms"]
    assert north["bank"]==south["bank"]==0
    a,b=inspect_sections("nov19" if c=="nov19" else "aug19")
    assert b["section_sha256"]==params["august"]["section_sha256"]
    j=net.channel_ids.index(TARGET)
    u,v,L,n,sec=net.channels[j]
    assert (net.node_ids[u],net.node_ids[v])==(390,388)
    assert len(sec)==2 and len(net.midpoints[j])==1
    original=(sec[0],net.midpoints[j][0],sec[1])
    assert abs(L-b["length"])<1.e-6 and abs(n-b["n"])<1.e-6
    delta=0.
    for old,ref in zip(original,a,strict=True):
        for x,y in zip(old,ref,strict=True):
            assert len(x)==len(y)
            delta=max(delta,max(abs(np.asarray(x)-np.asarray(y))))
    assert delta<1.e-4
    assert NEW not in net.channel_ids and len(net.channels)==len(net.midpoints)==len(h.initial[1])
    frac=south["share"]
    assert abs(north["share"]+frac-1)<1.e-12
    def mapped(f):
        return [tuple(v.tolist() for v in scaled(k,f,0.)) for k in original]
    main,side=mapped(1-frac),mapped(frac)
    peak=0.
    for old,x,y in zip(original,main,side,strict=True):
        np.testing.assert_array_equal(old[0],x[0])
        np.testing.assert_array_equal(old[0],y[0])
        for k in (1,2):
            peak=max(peak,max(abs(np.asarray(old[k])-np.asarray(x[k])-np.asarray(y[k])))/max(old[k]))
    assert peak<1.e-12
    z,q=h.initial[1][j]
    q=np.asarray(q)
    suffix=(south["dynamic_n"]/b["n"])
    net.channels[j]=(u,v,L,n,[main[0],main[2]])
    net.midpoints[j]=[main[1]]
    h.initial[1][j]=(z,(q*(1.-frac)).tolist())
    net.channels.append((u,v,L,n*suffix,[side[0],side[2]]))
    net.midpoints.append([side[1]])
    net.channel_ids.append(NEW)
    h.initial[1].append((list(z),(q*frac).tolist()))
    proof.update(branch=NEW,source=sha(SOURCE),fraction=frac,north_n=n,south_n=n*suffix,
                 section_max_delta=delta,section_closure=peak,length=L,original_points=len(z))


def move(t,g,f,proof):
    def block(cid):
        j=g.channel_ids.index(cid)
        return slice(g.net.first[j],g.net.last[j]+1)
    n,s=block(TARGET),block(NEW)
    assert len(t.c[n])==len(t.c[s]) and np.all(t.v[s]>0)
    before=t.mass()
    stock=t.c[n]*t.v[n]
    assert not np.any(t.c[s])
    t.c[n]*=(1.-f)
    t.c[s]=stock*f/t.v[s]
    assert np.min(t.c)>=0 and np.isfinite(t.c).all()
    error=abs(t.mass()-before)/before
    local=sum(abs(stock-t.c[n]*t.v[n]-t.c[s]*t.v[s]))/max(1.,sum(stock))
    assert max(error,local)<1.e-12
    proof.update(global_mass=error,arm_mass=local,delta_concentration=float(max(abs(t.c[n]-t.c[s]))),
                 total_mass=before,moved=f*sum(stock),cells=len(stock))


def ledger(flow,volume,d):
    err=np.diff(volume)-d*(flow[:,0]-flow[:,1])
    gross=d*abs(flow).sum()
    def interval(a,b):
        series=flow[a:b,1]
        pos=d*np.maximum(series,0.).sum()
        neg=-d*np.minimum(series,0.).sum()
        return dict(net=pos-neg,through=pos+neg,positive=pos,negative=neg,
                gained=volume[b]-volume[a],reversals=((series[1:]*series[:-1])<0).sum())
    days=round(86400/d)
    return dict(closure_relative=abs(err).sum()/max(gross,1.),peak_closure=max(abs(err)),
        gross=gross,total=interval(0,len(flow)),minimum=min(volume),peak=max(abs(flow).ravel()),
        days=[interval(i,min(i+days,len(flow))) for i in range(0,len(flow),days)])


def allow(c,arm):
    assert c in CASES and arm in SPLITS
    assert not (HERE/(c+"-"+arm+"-trace.json")).exists()
    def previous(name):
        return json.loads((HERE/(name+".json")).read_bytes())
    if c not in PILOT:
        assert previous("chadbourne-pilot")["extend"]
    if c!=PILOT[0]:assert previous("oct03-chtwin-trace")["control"]
    if arm!="chtwin":assert previous(c+"-chtwin-trace")["control"]
    if arm in ("chlow","chhigh"):assert previous("chadbourne-primary")["admit"]


def run(c,arm):
    allow(c,arm)
    key=c+"-"+arm
    start,end=clock(c)
    tick=time.perf_counter()
    folder=MC/c
    simulator=operate.simulate
    transport=breach.qd.run
    expand=runner.expand
    proof=dict(case=c,arm=arm)
    state=[]
    monitor_data=[]
    extra={}
    guide=western_freeze.points()
    cse=json.loads((HERE/(c+"-path-proof.json")).read_bytes())["positions_ft"]["CSE"]
    def regrid(net,h,*args,**kw):
        result=expand(net,h,*args,**kw)
        append(net,h,c,arm,proof)
        return result

    gridfn=adapted(source._solver_grid,"    # A carried reach",
        "    disp[90477] = disp[477]\n    # A carried reach")
    transferfn=adapted(source.transfer,"        if cid not in common:",
        "        if cid == 90477:\n            block.c[new]=0.0\n            continue\n        if cid not in common:")
    trial=adapted(breach.run,"old.channel_ids == g.channel_ids",
        "list(old.channel_ids) + [90477] == list(g.channel_ids)")
    def initial(base,warm,g,w,joins):
        t,p=transferfn(base,warm,g,w,joins)
        move(t,g,proof["fraction"],proof)
        return t,p

    def observe(op,h,specs,first,watch=None,points=False):
        assert points and watch is None and op.dt==300
        positions=[(ch,x/.3048) for name,ch,x in guide]+[cse]
        imposed=np.array(h.stage[0][1])
        def monitor(i,w):
            if w.time<=start:return
            z0,q0=w.at(512,7234.)
            z1,q1=w.at(513,0.)
            zn,qn=w.at(513,12967.)
            gate=w.op.gate_settings(GATE)
            monitor_data.append((w.time,z0,z1,zn,q0,q1,qn,*gate[-2:],w.at(*cse)[0]))
            if (w.time-start)%900:return
            state.append([w.time,*[w.at(*s)[0] for s in positions]])
        z,q,e,pts=simulator(op,h,specs,first,watch=monitor,points=True)
        np.testing.assert_array_equal(z[:,h.stage[0][0]],imposed)
        proof["prescribed_equal"]=True
        return z,q,e,pts

    def observe_ec(*args,**kw):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transport(*args,**kw)
        g=args[2]
        assert g.channel_ids[-1]==NEW
        added=[(name,g.channel_ids.index(ch),pos) for name,ch,pos in guide]
        added.append(("MSL other side",g.channel_ids.index(513),100*.3048))
        n=len(added)
        assert not any(g.channel_ids[ix] in (TARGET,NEW) for name,ix,d in args[5])
        i,y,r,b=transport(*args[:5],[*args[5],*added],*args[6:],**kw)
        extra.update(ec=y[:,-n:-1],other=y[:,-1])
        return i,y[:,:-n],r,b

    def review(st,w,y,labels):
        prior,old,issue,last=st[0],st[2],st[3],st[4]
        j=old.channel_ids.index(TARGET)
        assert w.flow.shape[1]==prior.flow.shape[1]+1
        ii=[j,len(old.channel_ids)]
        flow=w.flow[issue+1:last+1,ii].astype(float)
        volume=w.volume[issue:last+1,ii].astype(float)
        assert volume.min()>0 and np.isfinite(flow).all()
        reference=prior.flow[issue+1:last+1,j].astype(float)
        v0=prior.volume[0,j]
        init=w.volume[0,ii].astype(float).sum()
        error=abs(v0-init)/max(1.,abs(v0))
        change=max(abs(flow.sum(axis=1)-reference).ravel())/max(abs(reference).ravel())
        ledger0=ledger(reference,prior.volume[issue:last+1,j].astype(float),300)
        by={name:ledger(flow[:,n],volume[:,n],300) for n,name in enumerate(("north","south"))}
        by["combined"]=ledger(flow.sum(axis=1),volume.sum(axis=1),300)
        x=np.asarray(state)
        t=np.arange(start+900,end+1,900)
        assert x.shape==(len(t),6) and extra["ec"].shape==(len(t),4)
        assert np.isfinite(x).all() and np.isfinite(extra["ec"]).all() and extra["ec"].min()>=0
        np.testing.assert_array_equal(x[:,0],t)
        with np.load(western_freeze.WORK/(c+"-base-frozen.npz")) as v,np.load(MC/(c+"-base.npz")) as z:
            np.testing.assert_array_equal(v["t"],t)
            np.testing.assert_array_equal(z["t"],t)
            head=max(abs(v["own"]-x[:,1:]).ravel())
            new=max(abs(v["ec"]-extra["ec"]).ravel())
            oldec=max(abs(y-z["y"]).ravel())
        store=MC/(key+"-western.npz")
        np.savez_compressed(store,ec=extra["ec"],own=x[:,1:],t=t,flow=flow,volume=volume)
        names=[r[0] for r in labels]
        msl=names.index("Montezuma Slough at Roaring River")
        related=folder/(key+"-monitor.npz")
        trace=w.flow[issue+1:last+1,[old.channel_ids.index(k) for k in (511,512,513)]]
        stages=np.asarray(monitor_data)
        np.testing.assert_array_equal(stages[:,0],np.arange(start+300,end+1,300))
        np.savez_compressed(related,stages=stages,flow=trace,other=extra["other"],labels=names,msl=y[:,msl])
        proof.update(monitor_sha256=sha(related),
                    gross_to_marsh_m3=300*np.maximum(trace[:,1,1].astype(float),0.).sum(),
                    gross_to_river_m3=300*np.maximum(-trace[:,1,1].astype(float),0.).sum())
        proof.update(branches=by,station_stage_peak=head,station_ec_peak=new,
             unchanged_flow=change,old_ec_peak=oldec,previous=ledger0,initial_water=init,
             old_water=v0,water_error=error,strict=max(new,oldec)<=1.e-5,
             opposite_h=np.sum(flow[:,0,1]*flow[:,1,1]<0)/12.,
             western_sha=sha(store),labels=[x[0] for x in labels],points=guide)

    try:
        with (chdir(folder),patch.object(runner,"expand",regrid),
            patch.object(source,"_solver_grid",gridfn),patch.object(source,"transfer",initial),
            patch.object(breach,"HERE",MC),patch.object(breach,"frozen",gate_cases.historical),
            patch.object(breach.liberty_ports,"apply",gate_cases.unchanged),
            patch.object(operate,"simulate",observe),patch.object(breach.qd,"run",observe_ec)):
            trial(package(c),c,arm,review)
    except Exception as error:
        proof.update(exception=type(error).__name__)
        save(key+"-interrupted.json",proof)
        raise
    receipt=MC/(key+".json")
    q=json.loads(receipt.read_bytes())
    proof.update(runtime=time.perf_counter()-tick,receipt=sha(receipt),forecast=sha(MC/(key+".npz")),
           transport=q["residual"],minimum=q["minimum"],continuity=q["water_continuity"])
    physical=(max(proof["branches"][k]["closure_relative"] for k in proof["branches"])<1.e-6
             and proof["water_error"]<1.e-6 and q["residual"]<1.e-6 and q["minimum"]>=0 and
             q["water_continuity"]<1.e-6 and proof["prescribed_equal"])
    proof["numerical"]=bool(physical)
    if arm=="chtwin":
        proof["control"]=bool(physical and max(proof["old_ec_peak"],proof["station_ec_peak"])<.1 and
                  proof["station_stage_peak"]<1.e-4 and proof["unchanged_flow"]<1.e-4)
    save(key+"-trace.json",proof)
    print(key,proof.get("control"),proof["numerical"],proof["old_ec_peak"],
              proof["station_stage_peak"],proof["water_error"],proof["unchanged_flow"])


if __name__=="__main__":run(*sys.argv[1:])
