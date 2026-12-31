"""Run the mapped and bounding native geometries without reading station measurements."""
from functools import partial
from pathlib import Path
import json
import sys

import numpy as np

from common_water import STATIONS, places
from control import DAYS, CASES, digest, opened, project
from native_replay import check
from mapped import OPTIONS, attach, locations


def projected(net, water, points, ticks, day, mode):
    times = np.flatnonzero((ticks>CASES[day]["issue"]) & (ticks%900==0))
    flows, levels = [], []
    for code,f in zip(STATIONS.values(),places(),strict=True):
        if code==390:
            mouth = locations(mode)[1]
            assert mouth < f < 1.
            f = (f-mouth)/(1.-mouth)
            code = ("miner",4)
        assert 0. <= f <= 1.
        j = net.channel_ids.index(code)
        flow = water.flow[times,j].astype(float)
        stage = points.z[j][times].astype(float)
        flows.append(flow[:,0]*(1.-f)+flow[:,-1]*f)
        levels.append(stage[:,0]*(1.-f)+stage[:,-1]*f)
    return ticks[times],np.stack([np.column_stack(flows),np.column_stack(levels)],axis=2)


def simulate(base,reference,out,day,name):
    assert day in DAYS and name in OPTIONS
    proof = json.loads((reference/"receipt.json").read_bytes())[day]
    assert proof["water"] == CASES[day]["water_sha256"] and "stage" in proof["matching"]
    record = out/(day+"-"+name+".json")
    sample = record.with_suffix(".npz")
    assert not record.exists() and not sample.exists()
    ticks, grid, _, _ = opened(day)
    try:
        net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(attach,mode=name))
    except (ValueError,RuntimeError) as err:
        if not any(x in str(err).lower() for x in ("step","singular","converg","dry")):
            raise
        result = dict(day=day,mode=name,solver=False,failure=str(err))
    else:
        assert np.isfinite(w.flow).all() and np.isfinite(z).all() and np.min(w.volume)>0.
        result = dict(day=day,mode=name,solver=True,water=proof["water"],channels=len(net.channels),
                      pools=len(net.pools),divisions=len(p.flow_parts),minimum_volume_m3=float(np.min(w.volume)))
        if not name.startswith("plain"):
            result.update(check(net,run,p,e,z,sizes))
            if name!="direct":
                assert net.channel_ids[-1]==("prospect","spur")
                flux = w.flow[1:,-1].astype(float)
                volume = w.volume[:,-1].astype(float)
                delta = np.diff(volume)-run.dt*(flux[:,0]-flux[:,1])
                error = abs(delta).sum()/(abs(flux).sum()*run.dt*.5)
                result.update(spur_m3=float(volume.min()),spur_relative_error=float(error),
                              max_spur_residual_m3=float(abs(delta).max()),
                              outward_spur_m3s=float(-flux[:,0].min()),inward_spur_m3s=float(flux[:,0].max()))
                result["balances"] = bool(result["balances"] and error<.001)
        t,field = projected(net,w,p,ticks,day,name)
        with sample.open("xb") as stream:
            np.savez(stream,t=t,values=field)
        result["projection"] = digest(sample)
    with record.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,name,result["solver"],result.get("balances"),flush=True)


if __name__=="__main__":
    for arg in sys.argv[4:]:
        simulate(*(Path(p) for p in sys.argv[1:4]),*arg.split(":"))
