"""Solve frozen water-only geometries, gate conservation and seal both SGG projections."""
from functools import partial
from pathlib import Path
import json
import sys

import numpy as np

from common_water import STATIONS,places
from control import DAYS, CASES, digest, opened, project
from native_replay import check, volume
from overflow import integrate
from island_mesh import OPTIONS, LINK, PROSPECT, FULL, shag, connect, G, USGS, PRIMARY, SPLITS


def projected(net,water,points,ticks,day,mode):
    times = np.flatnonzero((ticks>CASES[day]["issue"]) & (ticks%900==0))

    def station(code,f):
        if code==390 and mode in PROSPECT:
            assert .73<f<1.
            code,f = ("miner",4),(f-.73)/.27
        if code==401:
            k = int(np.searchsorted(SPLITS,f)-1)
            code,f = shag(k),(f-SPLITS[k])/(SPLITS[k+1]-SPLITS[k])
        j = net.channel_ids.index(code)
        assert 0.<=f<=1.
        def estimate(x):
            x = x.astype(float)
            return x[:,0]*(1.-f)+x[:,-1]*f
        return np.column_stack([estimate(water.flow[times,j]),estimate(points.z[j][times])])

    mapped = dict(zip(STATIONS,places(),strict=True))
    assert mapped["SGG"]==PRIMARY and STATIONS["SGG"]==401
    values = [station(code,mapped[name]) for name,code in STATIONS.items()]
    return dict(t=ticks[times],values=np.stack(values,axis=1),usgs=station(401,USGS))


def budget(net,run,w,p,e,z,sizes,mode):
    result = {"arms":{},"surfaces":{}}
    if mode in PROSPECT:
        result["mapped"] = check(net,run,p,e,z,sizes)
    valid = result.get("mapped",{}).get("balances",True)
    codes = [shag(k) for k in range(6)]
    if mode not in ("plain","paired"):
        codes.extend(LINK)
    if mode in PROSPECT:
        codes.append(("prospect","spur"))
    assert np.min(w.volume)>0.
    for code in codes:
        j = net.channel_ids.index(code)
        flux = w.flow[1:,j].astype(float)
        water = w.volume[:,j].astype(float)
        raw = np.diff(water)-run.dt*(flux[:,0]-flux[:,1])
        gross = np.sum(abs(flux))*run.dt*.5
        fraction = float(np.sum(abs(raw))/gross)
        valid = valid and fraction<.001
        result["arms"][str(code)] = dict(residual=fraction,minimum_m3=float(water.min()),
                                         peak_residual_m3=float(abs(raw).max()),gross_m3=float(gross))
    split = mode in ("redistribute",*FULL)
    transfer = []
    for j,name in enumerate(net.pool_names):
        if name=="liberty" and not split:
            continue
        if name not in ("liberty","liberty_north","lower_yolo","lookout_3","lookout_4","lookout_5"):
            continue
        table,openings,idx = net.pools[j]
        size = sizes[j]
        assert idx<0 and size==len(openings)+1
        offset = sum(k+1 for k in sizes[:j])
        trace = np.vstack([run.initial[2][j],e[:,offset:offset+size]])
        water = volume(table,trace[:,0])
        np.testing.assert_allclose(water[1:],e[:,offset+size],rtol=1.e-10,atol=1.e-7)
        assert water.min()>0.
        flows = integrate(trace[:,1:],run,p.flow_parts,offset)
        if name.startswith("liberty"):
            transfer.append(flows[:,1])
        diff = np.diff(water)-run.dt*flows.sum(axis=1)
        relative = float(abs(diff).sum()/(run.dt*abs(flows).sum()))
        worst = opposing = 0.
        for arm,(node,a,b,_,_) in enumerate(openings):
            if name=="liberty" and arm==0:
                assert a!=b
                continue
            assert a==b and a>0.
            head = z[:,node]-trace[1:,0]
            q = trace[1:,arm+1]
            loss = q*abs(q)/(2.*G*a*a)
            worst = max(worst,float(abs(head-loss).max()))
            opposing = max(opposing,float(np.max(np.where(head*q<0.,abs(head),0.))))
        result["surfaces"][name] = dict(residual=relative,minimum_m3=float(water.min()),
                                        peak_m3=float(water.max()),head_error_m=worst,opposing_m=opposing,
                                        discharge_in_m3s=float(flows[:,0].max()),
                                        discharge_out_m3s=float(-flows[:,0].min()))
        valid = valid and relative<.001 and max(worst,opposing)<=.0002
    if split:
        assert len(transfer)==2
        error = float(np.max(abs(transfer[0]+transfer[1])))
        result["internal_error_m3s"] = error
        valid = valid and error<.0001
    return dict(**result,balances=bool(valid))


def run_trial(base,reference,out,day,mode):
    assert day in DAYS and mode in OPTIONS
    control = json.loads((reference/"receipt.json").read_bytes())[day]
    assert control["water"]==CASES[day]["water_sha256"] and "stage" in control["matching"]
    target = out/(day+"-"+mode+".json")
    sample = target.with_suffix(".npz")
    assert not target.exists() and not sample.exists()
    ticks,grid,_,_ = opened(day)
    result = dict(day=day,mode=mode,water=control["water"])
    try:
        net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(connect,mode=mode))
    except (RuntimeError,ValueError) as err:
        if not any(x in str(err).lower() for x in ("step","converg","dry","singular")):
            raise
        result.update(solver=False,failure=str(err))
    else:
        assert np.isfinite(w.flow).all() and np.isfinite(z).all()
        result.update(solver=True,channels=len(net.channels),pools=len(net.pools),divided_steps=len(p.flow_parts))
        result.update(budget(net,run,w,p,e,z,sizes,mode))
        with sample.open("xb") as stream:
            np.savez(stream,**projected(net,w,p,ticks,day,mode))
        result.update(projection=digest(sample))
    with target.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,mode,result["solver"],result.get("balances"),flush=True)


if __name__=="__main__":
    for arg in sys.argv[4:]:
        run_trial(*(Path(x) for x in sys.argv[1:4]),*arg.split(":"))
