"""Rebuild the old and new transport water from the *same* hydraulic pass."""
from copy import copy
import json
import sys
import time
from pathlib import Path
from unittest.mock import patch

import numpy as np
import fdmr_py
from fdmr_plugins.transport import state as transport
from fdmr_plugins.salinity import from_conductance
from warm import HERE, driver, check, record_for, sha, dump, solve, qd, means
from replay import water_check, setup, stations
from precision import water_stats


def continuity(w, dt, issue, last, divided):
    """Mark discrepancies by step against the larger of endpoint storage or throughput."""
    f = w.flow[issue+1:last+1].astype(float)
    v = w.volume[issue:last+1].astype(float)
    error = np.diff(v,axis=0) - dt*(f[:,:,0]-f[:,:,1])
    scale = np.maximum.reduce([v[1:],v[:-1],dt*abs(f[:,:,0]),dt*abs(f[:,:,1]),
                               np.ones_like(error)])
    relative = 1.e6*abs(error)/scale
    row = np.max(relative,axis=1)
    whole = np.array([i not in divided for i in range(issue+1,last+1)])
    return dict(whole_steps_over_ppm=int((row[whole]>1).sum()),
                whole_max_ppm=float(row[whole].max()),
                divided=[dict(step=i-issue, n=int((relative[i-issue-1]>1).sum()),
                              peak_m3=float(abs(error[i-issue-1]).max()),
                              peak_ppm=float(row[i-issue-1]))
                         for i in sorted(divided) if issue<i<=last])


def run(base,case):
    info = json.loads(Path(case+'-warm.json').read_bytes())
    ref = json.loads(record_for(case).read_bytes())
    assert check(base) == info['package']
    start,end = ref['origin'],ref['end']
    origin_read = transport.from_solver
    meta = dict(case=case, package=info['package'], native=sha(fdmr_py.__file__),
                original_water=info['water'], forecasts={})
    arrays = {}
    cache = {}

    def compare(net, run, e, points, *args, **kw):
        old = copy(points)
        old.flow_parts = {}
        before = origin_read(net,run,e,old,*args,**kw)
        water_check(before,info)
        after = origin_read(net,run,e,points,*args,**kw)
        count = len(after.flow)
        keep = np.ones(count, bool)
        rows = sorted(points.flow_parts)
        keep[rows] = False
        values = {}
        for key in ('flow','qext','opening_flow','volume','pool_volume'):
            a,b = getattr(before,key),getattr(after,key)
            assert np.array_equal(a[keep],b[keep])
            values[key] = int((a!=b).sum())
        for key in ('basin_volume','basin_flow'):
            for a,b in zip(getattr(before,key),getattr(after,key),strict=True):
                assert np.array_equal(a,b)
        meta.update(differences=values, durations={str(i):[v[0] for v in points.flow_parts[i]] for i in rows})
        cache.update(before=before, rows=rows)
        return after


    def paired(w, src, grid, first, last, initial, origin, settings, given, held, analysis, verify):
        assert origin == start and grid.dt == 300 and len(grid.channel_ids) == 553
        issue = qd.record_of(grid,origin)
        assert issue == info['issue']
        for arm,data in (('control',cache['before']),('updated',w)):
            meta[arm] = water_stats(data,grid,issue,last)
            meta[arm]['steps'] = continuity(data,grid.dt,issue,last,cache['rows'])
        cache.clear()
        clock = grid.t0 + grid.dt*np.arange(last+1)
        prior = np.full((301,len(grid.channel_ids)),np.nan)

        def observe(i,tr,*_):
            if i>=issue-300:
                prior[i-issue+300]=means(tr)

        _,_,saved,_ = qd.run(w,src,grid,first,issue,[],every=last+1,start=solve.snapshot(initial),
                             tally=observe)
        assert np.isfinite(prior).all()
        for area in (['river','marsh'] if case.startswith('nov') else ['river']):
            tr = solve.snapshot(saved)
            state = w,src,grid,issue,last,tr,clock,given,held,prior,analysis[issue-300:issue+1]
            row = setup(case,area,state,False)
            obs = stations(area,case,grid,given,held)
            row['stations'] = [a[0] for a in obs]
            row['minimum'] = float(tr.c.min())

            def guard(i,block,*_):
                assert np.isfinite(block.c).all()
                row['minimum'] = min(row['minimum'],float(block.c.min()))

            rr,y,_,budget = qd.run(w,src,grid,issue,last,obs,every=3,start=tr,tally=guard)
            assert row['minimum']>=0 and np.isfinite(y).all()
            if area == 'marsh':
                for j in (0,1):
                    y[:,j] = from_conductance(y[:,j])
            arrays[area]=y
            arrays['t']=clock[rr]
            row.update(budget=budget)
            meta['forecasts'][area]=row
        return {}

    sparse = case=='nov19'
    folder = '20261119T1200Z-asof' if sparse else 'run'
    opts = {} if sparse else dict(origin=start,end=end,warmup_days=7,
                                  conditional_observed_boundaries=True)
    tick = time.monotonic()
    with patch.object(driver,'paired',paired), patch.object(transport,'from_solver',compare):
        actual=driver.run(base/'region',base/folder,base/'gauges.sqlite','own',21,
                          dsstool=base/'runtime/dsstool',**opts)
    for k in ('effective_inputs_sha256','observation_store_sha256','region_sha256','origin','end','held_out'):
        assert actual[k]==ref[k],k
    assert check(base)==info['package']
    path=HERE/(case+'-adaptive.npz')
    assert not path.exists()
    np.savez_compressed(path,**arrays)
    meta.update(elapsed_s=time.monotonic()-tick, water=actual['own_water_sha256'],sha256=sha(path))
    dump(path.with_suffix('.json'),meta)
    print(case, len(meta['durations']),meta['control']['flags'],meta['updated']['flags'])


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),sys.argv[2])

