"""Unshifted native hydraulic tests of energy loss and restored flood area."""
from contextlib import chdir
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

import numpy as np
from fdmr_plugins import flooded
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.flooded import ground

import breach
import gate_cases
from marsh import GATE, HERE, MC, clock, package, save, sha


def geometry():
    """No calibration. Calculate coefficients from the survey only."""
    from flow_truth import channels
    routes=channels()
    survey=json.loads((HERE/"marsh-sections.json").read_bytes())
    out={}
    for key,s in survey.items():
        line=routes[int(key)][1]
        table=s["levels"]["1.0"]["table"]
        radius=table["area"]/table["perimeter"]
        w=table["width"]
        start=s["start_m"]
        x=np.arange(start,line.length+.0001,w)
        assert len(x)>=3
        def smooth(u):
            ds=np.linspace(max(u-w/2,start),min(u+w/2,line.length),11)
            return np.mean([line.interpolate(d).coords[0] for d in ds],axis=0)
        tangent=np.diff([smooth(u) for u in x],axis=0)
        tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        dot=np.clip((tangent[1:]*tangent[:-1]).sum(axis=1),-1.,1.)
        loss=np.sum(1-dot**2)
        n=routes[int(key)][0]["manning"]
        section=[r["metrics"]["friction"] for r in s["levels"].values()]
        delta=np.ravel([q["ratios_mean_middle_dropmax"] for q in section])-1
        accept=bool(min(q["fraction"] for q in s["levels"].values())>=.5 and (delta.min()>0 or delta.max()<0))
        ratio=section[0]["ratios_mean_middle_dropmax"][0] if accept else 1.
        out[key]=dict(original=n,width=w,pieces=len(x)-1,loss=loss,peak_angle_deg=np.degrees(np.arccos(dot.min())),
                      radius=radius,length=s["length"],passes_area_rule=accept,accepted_ratio=ratio,
                      sections=n*np.sqrt(ratio),bend=np.sqrt(n*n+loss*radius**(4/3)/(2*9.80665*s["length"])))
    save("pressure-coefficients.json",out)
    print({k:[round(x[m],5) for m in ("sections","bend")] for k,x in out.items()})


def island(variant):
    grid=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    ports=grid["spots"][variant]
    bed=np.array(grid["bed"],dtype=float)
    assert np.isfinite(bed).sum()==393
    cuts=[]
    for p in ports:
        assert p["modeled_offset_m"]<1000 and p["error_m"]<120
        bed[p["cell"]]=0.
        cuts.append((p["node"],[(p["cell"],p["side"])],[0.]))
    block=flooded.Block(grid["nx"],grid["ny"],grid["dx"],bed.tolist(),[.035]*len(bed),cuts,
                        grid["lon0"],grid["lat0"],["Approximate openings in a permitted restoration footprint"])
    side=flooded.layout(block.spec())
    assert len(side.bank_sign)==5
    return block,side


def budget(record,side):
    volume=record.volume.astype(float)
    assert np.isfinite(volume).all() and volume.min()>=0
    passed=record.passed[:,-5:].astype(float)*side.bank_sign[None,:]
    assert (passed[0]==0).all() and np.isfinite(passed).all()
    inventory=volume.sum(axis=1)
    err=np.diff(inventory)-passed[1:].sum(axis=1)
    gross=np.abs(passed).sum()
    score=dict(initial_m3=inventory[0],max_m3=inventory.max(),min_m3=inventory.min(),
               cumulative_abs_m3=abs(err).sum(),net_remainder_m3=err.sum(),gross_m3=gross,
               gross_fraction=abs(err).sum()/max(gross,1),
               fill_m3=np.maximum(passed,0).sum(axis=0).tolist(),
               drain_m3=np.maximum(-passed,0).sum(axis=0).tolist(),
               ever_wet=(volume>0).any(axis=0).sum())
    assert score["gross_fraction"]<1.e-6 and gross>0, score
    return score


def trial(c,arm):
    assert arm in ("bend","sections","rim","north")
    tick=time.perf_counter()
    issue,end=clock(c)
    name=c+"-"+arm
    new_land=arm in ("rim","north")
    original=ground.load
    sim=operate.simulate
    transport=breach.qd.run
    scratch=MC/c
    top=json.loads((HERE/"pressure-coefficients.json").read_bytes())
    climate=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    times=[]
    extra={}
    receipt=dict(case=c,arm=arm,storage=new_land)
    if new_land:
        block,layout=island(arm)

    def restore(*args,**kwargs):
        base=original(*args,**kwargs)
        return [*base,("bradmoor",block)] if new_land else base

    def apply(net,h,method):
        check=gate_cases.unchanged(net,h,method)
        if not new_land:
            for key,r in top.items():
                i=net.channel_ids.index(int(key))
                a,b,L,n,sec=net.channels[i]
                assert abs(L-r["length"])<1e-4 and abs(n-r["original"])<1e-6
                net.channels[i]=(a,b,L,r[arm],sec)
        return check

    def run(op,hyd,specs,first,watch=None,points=False):
        assert points and watch is None
        loc=climate["positions_ft"]["CSE"]
        def see(j,w):
            if w.time<=issue:
                return
            z0,q0=w.at(512,7234.)
            z1,q1=w.at(513,0.)
            zn,qn=w.at(513,12967.)
            zc,_=w.at(*loc)
            gate=w.op.gate_settings(GATE)
            times.append((w.time,z0,z1,zn,q0,q1,qn,*gate[-2:],zc))
        z,q,e,pts=sim(op,hyd,specs,first,watch=see,points=points)
        [(node,values)]=hyd.stage
        np.testing.assert_array_equal(z[:,node],values)
        receipt["prescribed_equal"]=True
        if new_land:
            receipt["island"]=budget(pts.blocks[-1],layout)
            print(name,receipt["island"],flush=True)
        return z,q,e,pts

    def score(*args,**kwargs):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transport(*args,**kwargs)
        _,_,g,_,_,obs,*_=args
        labels=[x[0] for x in obs]
        j=labels.index("Montezuma Slough at Roaring River")
        assert g.channel_ids[obs[j][1]]==512
        point=("MSL other side",g.channel_ids.index(513),100*.3048)
        if new_land:
            # The caller tracks channel and pool concentration. Check the island too.
            old_tally=kwargs["tally"]
            def tally(i,q,*tail):
                v=q.cb[-1]
                assert np.isfinite(v).all() and v.min()>=0
                receipt["minimum_island_ec"]=min(receipt.get("minimum_island_ec",np.inf),float(v.min()))
                old_tally(i,q,*tail)
            kwargs["tally"]=tally
        rr,y,tr,b=transport(*args[:5],[*obs,point],*args[6:],**kwargs)
        extra.update(other=y[:,-1],msl=y[:,j],labels=labels)
        return rr,y[:,:-1],tr,b

    old_transfer=breach.driver.own_water
    def transfer(*args,**kwargs):
        data=old_transfer(*args,**kwargs)
        receipt["transfer"]=data[-1]["transport"]["transfer"]
        return data

    def review(st,w,y,labels):
        data=np.asarray(times)
        np.testing.assert_array_equal(data[:,0],np.arange(issue+300,end+1,300))
        _,_,g,i,last,*_=st
        flow=w.flow[i+1:last+1,[g.channel_ids.index(k) for k in (511,512,513)]]
        f=scratch/(name+"-monitor.npz")
        np.savez_compressed(f,stages=data,flow=flow,**extra)
        receipt["monitor_sha256"]=sha(f)
        receipt["gross_to_marsh_m3"]=300*np.maximum(flow[:,1,1].astype(float),0).sum()
        receipt["gross_to_river_m3"]=300*np.maximum(-flow[:,1,1].astype(float),0).sum()

    with (chdir(scratch),patch.object(breach,"HERE",MC),patch.object(breach,"frozen",gate_cases.historical),
          patch.object(breach.liberty_ports,"apply",apply),patch.object(ground,"load",restore),
          patch.object(operate,"simulate",run),patch.object(breach.qd,"run",score),
          patch.object(breach.driver,"own_water",transfer)):
        breach.run(package(c),c,arm,review)
    receipt["elapsed_s"]=time.perf_counter()-tick
    save(name+"-trace.json",receipt)
    print(name,receipt["elapsed_s"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="geometry":
        geometry()
    else:
        for kind in sys.argv[2:]:
            trial(sys.argv[1],kind)
