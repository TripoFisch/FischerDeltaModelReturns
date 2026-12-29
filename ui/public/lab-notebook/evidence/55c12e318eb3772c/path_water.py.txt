"""Match a no-edit hydraulic run at the exact instants of both archived solvers."""
from datetime import datetime, timezone
import copy
import json
import sys
import time

import h5py
import numpy as np
from shapely.geometry import Point

from warm import driver
from flow_truth import channels, TRANSFORM
from fdmr_plugins.dsm2 import network, operate
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from fdmr_runner.shadow import expand
from marsh import clock, package, MC, TR, HERE, save, sha

FT=.3048


def positions(c,op):
    flags=json.loads((TR/(c+"-flags.json")).read_bytes())
    pts={r["site"]:(r["channel"],r["x"]/FT) for r in flags.values()
         if r["site"] in ("MSL","NSL","CSE","PCT","ANH","RVB","EMM","SSI")}
    assert len(pts)==8
    def length(k):
        return op.lengths[op.chan_index[k]]
    pts.update(MRZ=(441,length(441)),river_side=(512,7234.),marsh_side=(513,0.))
    geo=channels()
    m=json.loads((MC/(c+"-port.json")).read_bytes())["metadata"]
    p=Point(TRANSFORM(float(m["lon"]),float(m["lat"])))
    k=min(range(436,442),key=lambda j: geo[j][1].distance(p))
    line=geo[k][1]
    pts["port"]=(k,line.project(p,normalized=True)*length(k))
    for ch,dist in pts.values():
        assert 0<=dist<=length(ch)+.00001
    return pts, {"NOAA":m,"offset_m":line.distance(p), "fraction":line.project(p,normalized=True)}


def prepare(c):
    pkg=package(c)
    issue,end=clock(c)
    folder=pkg/("20261119T1200Z-asof" if c=="nov19" else "run")
    tf=driver.output.tidefile(folder)
    with h5py.File(tf,"r") as h:
        flow=h["hydro/data/channel flow"]
        t0=tidefile_start(flow.attrs["start_time"][0])
        dt,records=int(interval_s(flow.attrs["interval"][0])),flow.shape[0]
    opts={} if c=="nov19" else dict(end=end,warmup_days=7)
    first,steps=driver.own_window(t0,dt,records,21,issue,**opts)
    assert dt==300 and t0+(first+steps)*dt==end
    net,hydro=network.read(tf,first,steps)
    [(node,surface)]=hydro.stage
    assert net.node_ids[node]==361
    prescribed=np.array(surface,copy=True)
    net,run,op,specs=operate.prepare(tf,net,hydro,first,str(pkg/"runtime/dsstool"))
    net,run=copy.deepcopy((net,run))
    expand(net,run,op,pkg/"region",datetime.fromtimestamp(t0+first*dt,timezone.utc).date())
    return net,run,op,specs,tf,first,node,prescribed


def trace(c):
    start=time.perf_counter()
    issue,end=clock(c)
    net,run,op,specs,tf,first,node,prescribed=prepare(c)
    pts,receipt=positions(c,op)
    print(c,pts,flush=True)
    op.sv=operate.solver(net,run,specs)
    h=operate.run_up(op,tf,first)
    own,other,t=[],[],[]
    def collect(i,w):
        if w.time<=issue:
            return
        t.append(w.time)
        h.s=first+1+i
        own.append([w.at(*s) for s in pts.values()])
        other.append([h.at(*s) for s in pts.values()])
    z,_,_=operate.simulate(op,run,specs,first,watch=collect)
    np.testing.assert_array_equal(t,np.arange(issue+300,end+1,300))
    assert net.node_ids[node]==361
    print(c,"boundary mismatch",abs(z[:,node]-prescribed).max(),flush=True)
    np.testing.assert_array_equal(z[:,node],prescribed)
    data=np.array(own)
    fn=MC/c/(c+"-base-monitor.npz")
    assert sha(fn)==json.loads((HERE/(c+"-base-trace.json")).read_bytes())["monitor_sha256"]
    with np.load(fn) as f:
        s=f["stages"]
        np.testing.assert_array_equal(t,s[:,0])
        idx=[list(pts).index(k) for k in ("river_side","marsh_side","NSL")]
        dz=np.max(abs(data[:,idx,0]-s[:,1:4]))
        dq=np.max(abs(data[:,idx,1]-s[:,4:7]))
        assert dz<=1.e-5 and dq<=1.e-4
    export=MC/(c+"-path.npz")
    np.savez_compressed(export,t=t,stations=list(pts),own=data,hydro=np.array(other),
                        imposed=prescribed[-len(t):]/FT)
    save(c+"-path-proof.json",dict(positions_ft=pts,projection=receipt,control_z_ft=dz,control_q_cfs=dq,
                                   n=len(t),prescribed_equal=True,sha256=sha(export),runtime_s=time.perf_counter()-start))
    print(c,'path ok',time.perf_counter()-start,flush=True)


if __name__=="__main__":
    for name in sys.argv[1:]:
        trace(name)
