"""A hydraulic interior cut which preserves every original station coordinate."""
from contextlib import contextmanager
from unittest.mock import patch
import json
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import operate
from marsh import CASES,HERE,MC,GATE,clock,save,sha
from path_water import prepare,FT

LEG=95131
NODE=95132


def split(net,run,op,point):
    assert point in (1,2)
    assert NODE not in net.node_ids and LEG not in net.channel_ids
    i=net.channel_ids.index(513)
    assert i==op.chan_index[513]
    left,right,L,n,sec=net.channels[i]
    assert (net.node_ids[left],net.node_ids[right])==(418,420)
    middle=net.midpoints[i]
    nz,ic,els=run.initial
    h,q=ic[i]
    assert len(sec)==len(middle)+1==len(h)==len(q)==7
    reference=json.loads((HERE/"wetland-crossing.json").read_bytes())
    measured=reference["cases"]["aug19"]
    assert abs(measured["length_m"]-L)<1e-5
    distances=np.linspace(0,L,7)
    np.testing.assert_allclose(distances,measured["computation_m"],rtol=0,atol=1e-5)
    assert len(net.channels)==len(net.channel_ids)==len(ic)==len(net.midpoints)
    assert net.nodes==len(net.node_ids)==len(nz)
    joint=net.nodes
    j=len(ic)
    net.nodes+=1
    net.node_ids.append(NODE)
    nz.append(h[point])
    net.channels[i]=(left,joint,distances[point],n,sec[:point+1])
    net.midpoints[i]=middle[:point]
    ic[i]=(h[:point+1],q[:point+1])
    net.channels.append((joint,right,L-distances[point],n,sec[point:]))
    net.midpoints.append(middle[point:])
    ic.append((h[point:],q[point:]))
    net.channel_ids.append(LEG)
    assert op.sections==net.channels
    # Existing channel and midpoint lists retained by reference.
    assert all(a is b for a,b in zip(sec,net.channels[i][4]+net.channels[j][4][1:],strict=True))
    assert all(a is b for a,b in zip(middle,net.midpoints[i]+net.midpoints[j],strict=True))
    for k,field in enumerate((h,q)):
        assert field==ic[i][k]+ic[j][k][1:]
        assert ic[i][k][-1]==ic[j][k][0]
    assert abs(net.channels[i][2]+net.channels[j][2]-L)<1e-9
    assert abs(op.lengths[i]*FT-L)<1e-5
    return dict(original=i,leg=j,split=point,node=joint,length_m=L,at_m=distances[point],
                projected_offset_m=abs(distances[point]-measured["x_m"]),
                initial_stage_m=h[point],initial_flow_m3s=q[point],manning=n)


@contextmanager
def distances_for_rules(info):
    # During the rule warmup HydroWater.at retains the archived coordinates.
    # For research trajectories choose the correct side, retaining the external
    # channel number. At the shared point use the first (gate-side) leg.
    read=operate.OurWater.at
    area=operate.Operated.area_ft2
    def select(c,d):
        x=np.clip(d*FT,0.,info["length_m"])
        if x<=info["at_m"]:return c,x,info["at_m"]
        return info["leg"],x-info["at_m"],info["length_m"]-info["at_m"]
    def at(self,ch,d):
        if ch!=513:return read(self,ch,d)
        c,x,L=select(info["original"],d)
        z,q,_=self.sv.channel(c)
        pos=np.linspace(0,L,len(z))
        return float(np.interp(x,pos,z))/FT,float(np.interp(x,pos,q))/operate.CFS
    def local_area(self,c,d,z):
        if c!=info["original"]:return area(self,c,d,z)
        k,x,L=select(c,d)
        m=len(self.sections[k][4])
        p=x/L*(m-1)
        l=min(int(p),m-2)
        a=self.sv.area(k,l,z*FT)
        b=self.sv.area(k,l+1,z*FT)
        return (a+(b-a)*(p-l))/FT**2
    with patch.object(operate.OurWater,"at",at),patch.object(operate.Operated,"area_ft2",local_area):
        yield


def proof(c,point):
    tic=time.perf_counter()
    issue,end=clock(c)
    original=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    f=MC/(c+"-path.npz")
    assert original["sha256"]==sha(f)
    pts=original["positions_ft"]
    net,h,op,specs,tf,first,node,forcing=prepare(c)
    info=split(net,h,op,point) if point else None
    x=net.channel_ids.index(513)
    with np.load(f) as a:
        t=a["t"]
        np.testing.assert_array_equal(t,np.arange(issue+300,end+1,300))
        assert list(pts)==a["stations"].tolist()
        ref=a["own"].copy()
    monitor=MC/c/(c+"-base-monitor.npz")
    assert sha(monitor)==json.loads((HERE/(c+"-base-trace.json")).read_bytes())["monitor_sha256"]
    with np.load(monitor) as b:
        gate=b["stages"][:,7:9]
    op.sv=operate.solver(net,h,specs)
    data=[]
    depth=[]
    def watch(i,w):
        parts=[x,info["leg"]] if point else [x]
        for k in parts:
            z,q,_=w.sv.channel(k)
            assert len(net.channels[k][4])==len(z)
            depth.append(min(row-sec[0][0] for row,sec in zip(z,net.channels[k][4],strict=True)))
        if w.time>issue:
            data.append((w.time,[w.at(*loc) for loc in pts.values()],w.op.gate_settings(GATE)[-2:]))
    from contextlib import nullcontext
    with distances_for_rules(info) if point else nullcontext():
        operate.run_up(op,tf,first)
        z,q,els=operate.simulate(op,h,specs,first,watch=watch)
    np.testing.assert_array_equal(forcing,z[:,node])
    np.testing.assert_array_equal(t,[r[0] for r in data])
    own=np.array([r[1] for r in data])
    status=np.array([r[2] for r in data])
    assert own.shape==ref.shape and all(np.isfinite(a).all() for a in (q,z,own,els,depth))
    delta=np.max(np.abs(own-ref),axis=0)
    dz,df=delta.max(axis=0)
    pair=q[:,x,1]
    second=q[:,info["leg"],0] if point else pair
    balance=np.abs(pair-second)
    fraction=balance.sum()/max(abs(pair).sum(),1)
    dgate=np.max(np.abs(status-gate))
    valid=dz<=1e-5 and df<=1e-4 and fraction<1e-6 and balance.max()<1e-5 and min(depth)>0 and dgate==0
    r=dict(case=c,point=point,seconds=time.perf_counter()-tic,proof=original["sha256"],
           gate=sha(monitor),junction=info,cycle_forcing_equal=True,pairs=len(t),steps=h.steps,
           peak_stage_ft=dz,peak_flow_cfs=df,gate_change=dgate,min_depth_m=min(depth),
           absolute_remainder_m3=balance.sum()*h.dt,gross_m3=abs(pair).sum()*h.dt,
           relative=fraction,peak_m3s=balance.max(),stations=dict(zip(pts,delta.tolist())),
           pass_identity=valid)
    save(f"cut{point}-{c}.json",r)
    print(c,point,"identity",valid,"dz",dz,"dq",df,"budget",fraction,"sec",r["seconds"],flush=True)
    return r


def collect():
    summary={}
    for p in (1,0,2):
        for c in CASES:
            f=HERE/f"cut{p}-{c}.json"
            if f.exists():summary[f.stem]=json.loads(f.read_bytes())
    save("channel-cut.json",summary)


if __name__=="__main__":
    if sys.argv[1]=="collect":collect()
    else:
        for c in sys.argv[2:]:
            assert c in CASES
            proof(c,int(sys.argv[1]))
