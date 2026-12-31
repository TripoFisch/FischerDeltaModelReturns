"""A reversible rectangular overflow device in the fully coupled northern pool."""
from functools import partial
from pathlib import Path
import json
import sys

import h5py
import numpy as np

from fdmr_plugins.dsm2 import driver
from fdmr_plugins.transport import state

from control import DAYS, CASES, ARCHIVE, opened, project, digest
from mapped import attach
from native_replay import volume
from native_spur import projected
from passage import FT
from overtop import CREST, LENGTH

G = 9.81
FACTOR = (2./3.)**1.5/np.sqrt(2.)
OPTIONS = {"crest":(307,0.), "lower_node":(308,0.), "low_lip":(307,-.10), "high_lip":(307,.10)}


def datum(source):
    assert driver.DATUM=="NAVD88" and FT==.3048
    with h5py.File(source/ARCHIVE,"r") as f:
        h = f["hydro"]
        assert h.attrs["Hydro Version"].decode()=="v8.5.1"
        path = h["input/boundary_stage"][0]["path"].decode()
        assert path=="/FILL+CHAN/RSAC054/STAGE//15MIN/FDMR-LIVE/"
    return dict(grid=driver.DATUM,ft_to_m=FT,version="v8.5.1",stage=path,design_m=CREST)


def add_lip(net,run,op,specs,mode):
    attach(net,run,op,specs,"mapped")
    code,change = OPTIONS[mode]
    nd = net.node_ids.index(code)
    p = len(net.pools)-2
    assert net.pool_names[p]=="prospect_north"
    assert all(k!=p for k,_,_ in run.params)
    assert all(k!=p for k,_,_,_ in specs["pool_gates"])
    area,slots,param = net.pools[p]
    assert param==-1 and len(slots)==2
    slots.append((nd,0.,0.,-1,[]))
    dev = (0,LENGTH,CREST+change,10.,1.,float(FACTOR),float(FACTOR),1.,1.)
    specs["pool_gates"].append((p,2,[dev],0))
    # Keep the gate device count separate from the three actual flow connections.
    run.initial[2][p].extend([0.,0.])
    assert net.pool_columns[p+1][-1]+1==sum(map(len,net.pool_columns))
    net.pool_columns[p].append(sum(map(len,net.pool_columns)))


def ideal(top,tail,crest):
    upstream = np.maximum(np.maximum(top,tail)-crest,0.)
    downstream = np.maximum(np.minimum(top,tail)-crest,0.)
    loss = upstream-downstream
    coefficient = LENGTH*FACTOR*np.sqrt(2.*G)*upstream
    free = np.sign(top-tail)*coefficient*np.sqrt(upstream)
    actual = np.sign(top-tail)*coefficient*np.sqrt(loss)
    return actual,free,upstream,downstream,coefficient


def integrate(flux,plan,parts,offset):
    weights = flux[1:]*plan.theta+flux[:-1]*(1.-plan.theta)
    for i,record in parts.items():
        left,_,terms,_,_ = state._part_weights(record,plan.dt,plan.theta)
        weights[i-1] = left*flux[i-1]+terms[offset+1:offset+1+flux.shape[1]]
    return weights


def inspect(net,run,p,e,z,sizes,w,ticks,day,mode):
    assert sizes[-2:]==[5,3]
    offset = sum(k+1 for k in sizes[:-2])
    sides,checks = [],[]
    peak_head = opposite = 0.
    for k,col in enumerate((offset,offset+6)):
        j = len(net.pools)-2+k
        links = net.pools[j][1]
        number = len(links)
        previous = np.array(run.initial[2][j])[:1+number]
        history = np.vstack([previous,e[:,col:col+1+number]])
        stored = volume(net.pools[j][0],history[:,0])
        np.testing.assert_allclose(stored[1:],e[:,col+sizes[j]],rtol=1.e-10,atol=1.e-7)
        carried = integrate(history[:,1:],run,p.flow_parts,col)
        sides.append(carried)
        residual = np.diff(stored)-run.dt*carried.sum(axis=1)
        assert np.all(stored>0.)
        checks.append(dict(minimum_m3=float(stored.min()),max_residual_m3=float(abs(residual).max()),
                           absolute_residual_m3=float(abs(residual).sum()),
                           inlet_m3=float(abs(carried[:,0]).sum()*run.dt)))
        for arm,(node,c,b,_,_) in enumerate(links[:2]):
            assert c==b and c>0.
            q = history[1:,arm+1]
            delta = z[:,node]-history[1:,0]
            peak_head = max(peak_head,float(np.max(abs(delta-q*abs(q)/(2.*G*c*c)))))
            opposite = max(opposite,float(np.max(np.where(delta*q<0.,abs(delta),0.))))
    code,increment = OPTIONS[mode]
    river,basin = z[:,net.node_ids.index(code)],e[:,offset]
    q,device = e[:,offset+3],e[:,offset+4]
    expected,free,high,low,c = ideal(river,basin,CREST+increment)
    assert float(high.max())<10.
    wrong = (river-basin)*q<0.
    link = float(np.max(abs(q-device)))
    active = c>0.
    dead = float(np.max(abs(q[~active]),initial=0.))
    head = np.divide(q*abs(q),c*c,where=active,out=np.zeros_like(q))
    residual = np.where(active,abs(head-np.sign(river-basin)*(high-low)),0.)
    head_error = float(np.max(residual))
    disagreement = float(np.max(abs(q-expected)))
    # A small residual in q² at an arbitrarily small wet depth can imply a large apparent
    # head defect. Retain that strict screen and show the absolute discharge discrepancy.
    excess = float(np.max(np.maximum(abs(q)-abs(free),0.)))
    closure = float(np.max(abs(sides[0][:,1]+sides[1][:,1])))
    error = sum(a["absolute_residual_m3"] for a in checks)/sum(a["inlet_m3"] for a in checks)
    assert net.channel_ids[-1]==("prospect","spur")
    flux = w.flow[1:,-1].astype(float)
    delta = np.diff(w.volume[:,-1].astype(float))-run.dt*(flux[:,0]-flux[:,1])
    spur = float(abs(delta).sum()/(abs(flux).sum()*run.dt*.5))
    usage = (ticks[1:]>CASES[day]["issue"]) & (ticks[1:]<=CASES[day]["last"])
    assert int(usage.sum())==(3984 if day=="11-19" else 4032)
    transport = sides[0][usage,2]*run.dt
    blocks = np.count_nonzero(usage & wrong & (abs(q)>1.e-4))
    separated = np.count_nonzero(usage & (low>0.))
    split_count = sum(bool(usage[i-1]) for i in p.flow_parts)
    metrics = dict(crest_m=CREST+increment,node=code,steps=int(usage.sum()),
                   river_peak_m=float(river[usage].max()),basin_peak_m=float(basin[usage].max()),
                   submerged=int(separated),active=int(np.count_nonzero(usage & active)),
                   peak_inward_m3s=float(q[usage].max()),peak_outward_m3s=float(-q[usage].min()),
                   peak_free_m3s=float(np.max(abs(free[usage]))),
                   inward_m3=float(np.maximum(transport,0.).sum()),
                   outward_m3=float(np.maximum(-transport,0.).sum()),
                   frozen_free_index_m3=float(np.sum(abs(free[usage]))*run.dt),
                   drowned_reduction_index_m3=float(np.sum(abs(free[usage])-abs(expected[usage]))*run.dt),
                   reversed_index_m3=float(np.sum(np.maximum(-expected[usage],0.))*run.dt),
                   opposed=int(blocks),subdivisions=int(split_count))
    passes = (closure<1.e-4 and error<.001 and max(peak_head,opposite,head_error)<=2.e-4 and
              spur<.001 and link<=1.e-4 and dead<=1.e-4 and blocks==0)
    return dict(surfaces=checks,balances=bool(passes),overflow=metrics,opening_difference_m3s=link,
                inactive_max_m3s=dead,law_head_m=head_error,law_flow_m3s=disagreement,
                free_index_excess_m3s=excess,max_link_residual_m3s=closure,cumulative_error_fraction=error,
                max_head_difference_m=peak_head,max_opposing_head_m=opposite,spur_relative_error=spur)


def simulate(base,ver,out,day,mode):
    assert mode in OPTIONS and day in DAYS
    key = datum(base)
    source = json.loads((ver/"receipt.json").read_bytes())[day]
    assert source["water"]==CASES[day]["water_sha256"] and "stage" in source["matching"]
    target = out/(day+"-"+mode+".json")
    path = target.with_suffix(".npz")
    assert not target.exists() and not path.exists()
    ticks,grid,_,_ = opened(day)
    try:
        net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(add_lip,mode=mode))
    except (ValueError,RuntimeError) as err:
        if not any(x in str(err).lower() for x in ("step","singular","converg","dry")):
            raise
        record = dict(day=day,mode=mode,datum=key,solver=False,failure=str(err))
    else:
        assert np.isfinite(w.flow).all() and np.isfinite(z).all() and np.min(w.volume)>0.
        record = inspect(net,run,p,e,z,sizes,w,ticks,day,mode)
        record.update(day=day,mode=mode,datum=key,solver=True,water=source["water"],
                      minimum_volume_m3=float(w.volume.min()),divisions=len(p.flow_parts))
        t,field = projected(net,w,p,ticks,day,"mapped")
        with path.open("xb") as stream:
            np.savez(stream,t=t,values=field)
        record["projection"] = digest(path)
    with target.open("x") as f:
        json.dump(record,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,mode,record["solver"],record.get("balances"),flush=True)


if __name__=="__main__":
    for task in sys.argv[4:]:
        simulate(*(Path(p) for p in sys.argv[1:4]),*task.split(":"))
