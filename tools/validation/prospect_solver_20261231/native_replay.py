"""Couple two reversible openings to the full operated network and audit both storage budgets."""
from functools import partial
from pathlib import Path
import json
import sys

import numpy as np
from fdmr_plugins.transport import state

from common_water import STATIONS, places
from control import DAYS, CASES, digest, opened, project
from native_pools import BRANCH, OPTIONS, G, connect


def volume(table, z):
    levels, areas = map(np.array, table)
    if np.any(z < levels[0]) or np.any(z > levels[-1]):
        raise ValueError("Level outside registered area curve")
    totals = np.r_[0., np.cumsum(np.diff(levels)*(areas[:-1]+areas[1:])/2)]
    j = np.clip(np.searchsorted(levels,z)-1, 0, len(levels)-2)
    return totals[j]+(z-levels[j])*(areas[j]+np.interp(z,levels,areas))/2


def check(net, run, points, elements, heads, sizes):
    steps = run.steps
    assert sizes[-2:] == [3,3]
    offset = sum(x+1 for x in sizes[:-2])
    lengths = [offset,offset+4]
    bins = [len(net.pools)-2, len(net.pools)-1]
    surfaces = np.asarray([net.pools[j][0][1] for j in bins])
    assert surfaces.min() > 0
    pairs = []
    worst = energy = 0.
    sides = []
    for pos,p in zip(lengths,bins,strict=True):
        start = np.asarray(run.initial[2][p])[None]
        path = np.concatenate([start,elements[:,pos:pos+3]])
        stored = volume(net.pools[p][0],path[:,0])
        np.testing.assert_allclose(stored[1:],elements[:,pos+3],rtol=1.e-10,atol=1.e-7)
        now = path[:,1:]
        carried = now[1:]*run.theta + now[:-1]*(1.-run.theta)
        for i,parts in points.flow_parts.items():
            left,_,terms,_,_ = state._part_weights(parts,run.dt,run.theta)
            carried[i-1] = left*now[i-1]+terms[pos+1:pos+3]
        sides.append(carried)
        differences = np.diff(stored)-run.dt*carried.sum(axis=1)
        assert len(differences)==steps and stored.min()>0
        pairs.append(dict(minimum_m3=float(stored.min()), peak_m3=float(stored.max()),
                          level_range_m=[float(path[:,0].min()),float(path[:,0].max())],
                          max_residual_m3=float(np.max(abs(differences))),
                          absolute_residual_m3=float(np.sum(abs(differences))),
                          inlet_m3=float(np.sum(abs(carried[:,0]))*run.dt),
                          inward_peak_m3s=float(carried[:,0].max()),
                          outward_peak_m3s=float(-carried[:,0].min())))
        for j,(node,c,b,_,_) in enumerate(net.pools[p][1]):
            q = now[1:,j]
            assert c==b and c>0
            head = heads[:,node]-path[1:,0]
            loss = q*abs(q)/(2.*G*c*c)
            worst = max(worst,float(abs(head-loss).max()))
            energy = max(energy,float(np.max(np.where(head*q<0.,abs(head),0.))))
    error = float(np.max(abs(sides[0][:,1]+sides[1][:,1])))
    volume_error = sum(a["absolute_residual_m3"] for a in pairs)/sum(a["inlet_m3"] for a in pairs)
    passed = error<1.e-4 and volume_error < 1.e-3 and max(worst,energy) <= 2.e-4
    return dict(surfaces=pairs, max_link_residual_m3s=error, max_head_difference_m=worst,
                max_opposing_head_m=energy, cumulative_error_fraction=volume_error, balances=passed)


def projected(net, water, points, ticks, day):
    times = np.flatnonzero((ticks>CASES[day]["issue"]) & (ticks%900==0))
    flows, levels = [], []
    for code,f in zip(STATIONS.values(),places(),strict=True):
        if code in BRANCH:
            code, f = (("lower",code),2*f-1) if f>.5 else (code,2*f)
        assert 0.<=f<=1.
        j = net.channel_ids.index(code)
        flow = water.flow[times,j].astype(float)
        stage = points.z[j][times].astype(float)
        flows.append(flow[:,0]*(1.-f)+flow[:,-1]*f)
        levels.append(stage[:,0]*(1.-f)+stage[:,-1]*f)
    return ticks[times], np.stack([np.column_stack(flows),np.column_stack(levels)],axis=2)


def solve(base, reference, out, day, name):
    assert day in DAYS and name in OPTIONS
    prior = json.loads((reference/"receipt.json").read_bytes())[day]
    assert prior["water"] == CASES[day]["water_sha256"] and "stage" in prior["matching"]
    rec = out/(day+"-"+name+".json")
    sample = rec.with_suffix(".npz")
    assert not rec.exists() and not sample.exists()
    ticks, grid, _, _ = opened(day)
    try:
        net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(connect,mode=name))
    except (ValueError, RuntimeError) as err:
        # Do not fabricate a trajectory after a failure of the native solver.
        if not any(x in str(err).lower() for x in ("step", "singular", "converg", "dry")):
            raise
        result = dict(day=day, mode=name, solver=False, failure=str(err))
    else:
        assert np.isfinite(w.flow).all() and np.isfinite(z).all() and np.min(w.volume)>0.
        result = dict(day=day,mode=name,solver=True,water=prior["water"],channels=len(net.channels),
                      pools=len(net.pools),divisions=len(p.flow_parts),minimum_volume_m3=float(np.min(w.volume)))
        if name != "split":
            result.update(check(net,run,p,e,z,sizes))
        t,records = projected(net,w,p,ticks,day)
        with sample.open("xb") as f:
            np.savez(f,t=t,values=records)
        result["projection"] = digest(sample)
    with rec.open("x") as f:
        json.dump(result,f,allow_nan=False,indent=2)
        f.write("\n")
    print(day,name,result["solver"],result.get("balances"),flush=True)


if __name__ == "__main__":
    for arg in sys.argv[4:]:
        solve(*(Path(p) for p in sys.argv[1:4]), *arg.split(":"))
