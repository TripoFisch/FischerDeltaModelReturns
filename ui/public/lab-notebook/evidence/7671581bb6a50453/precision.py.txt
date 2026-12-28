"""Isolate the effect of the Newton stopping tolerance on the two November starts."""
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

import numpy as np

from warm import HERE, check, driver, dump, load, means, qd, record_for, sha, solve
from replay import setup, stations
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.salinity import from_conductance

TARGETS = (489, 490)


def water_stats(water, grid, issue, last):
    """Signed residual against prescribed mean flows, calculated in float64."""
    dt = grid.dt
    q = water.flow[issue+1:last+1].astype(float)
    v = water.volume[issue:last+1].astype(float)
    a, b = q[:,:,0], q[:,:,1]
    enters = dt*(a.clip(min=0) - b.clip(max=0))
    leaves = dt*(b.clip(min=0) - a.clip(max=0))
    res = np.diff(v, axis=0) - (enters - leaves)
    idx = [grid.channel_ids.index(i) for i in TARGETS]
    records = {}
    for j, pos in zip(TARGETS, idx):
        k = int(np.argmax(abs(res[:,pos])))
        records[str(j)] = dict(worst_step=k+1, signed_m3=float(res[k,pos]),
                                smaller_store_m3=float(v[k:k+2,pos].min()))
    cases = []
    for i in range(0,len(q),300):
        sl = slice(i,i+300)
        end = min(i+300,len(q))
        norm = np.maximum.reduce([v[i],v[end],enters[sl].sum(0),leaves[sl].sum(0),
                                  np.ones_like(v[0])])
        error = res[sl].sum(0)
        ppm = error/norm*1.e6
        worst = int(np.argmax(abs(ppm)))
        cases.append(dict(last_step=end, count=int((abs(ppm)>1).sum()),
                          worst_channel=str(grid.channel_ids[worst]), worst_ppm=float(ppm[worst]),
                          ppm=ppm[idx].tolist(), signed_m3=error[idx].tolist(), scale_m3=norm[idx].tolist()))
    return dict(blocks=cases, sensors=records, flags=sum(x['count'] for x in cases),
                visits=553*len(cases), storage_dtype=str(water.volume.dtype),
                flow_dtype=str(water.flow.dtype))


def run(base, case):
    ref = json.loads(record_for(case).read_bytes())
    source = check(base)
    info = json.loads((HERE / (case+'-marsh.json')).read_bytes())
    assert source == info['warm']['package']
    old = load(case)
    result = dict(control=water_stats(old[0], old[2], old[3], old[4]), package=source)
    del old
    start, end = ref['origin'], ref['end']
    path = HERE / (case+'-precision.npz')
    assert not path.exists()
    calls = []
    original = operate.solver

    def tighter(net, run, specs, *args, **kw):
        assert not args and 'tolerance' not in kw
        calls.append(len(net.channels))
        return original(net, run, specs, tolerance=1.e-6, **kw)

    def paired(water, src, grid, first, last, initial, origin, settings, given, held, analysis, verify):
        assert origin == start and grid.dt == 300 and len(grid.channel_ids) == 553
        issue = qd.record_of(grid, origin)
        result['tight'] = water_stats(water,grid,issue,last)
        clock = grid.t0 + grid.dt * np.arange(last+1)
        prior = np.full((301,len(grid.channel_ids)), np.nan)

        def tally(i, tr, *_):
            if i >= issue-300:
                prior[i-issue+300] = means(tr)

        _,_,tr,_ = qd.run(water,src,grid,first,issue,[],every=last+1,
                          start=solve.snapshot(initial),tally=tally)
        assert np.isfinite(prior).all()

        state = water,src,grid,issue,last,tr,clock,given,held,prior,analysis[issue-300:issue+1]
        result['start'] = setup(case, 'marsh', state, False)
        assert result['start']['supported']
        obs = stations('marsh',case,grid,given,held)
        assert [s[0] for s in obs] == info['runs']['control']['stations']
        rr,y,_,budget = qd.run(water,src,grid,issue,last,obs,every=3,start=tr)
        result['budget'] = budget
        for j in (0,1):
            y[:,j] = from_conductance(y[:,j])
        assert np.isfinite(y).all()
        np.savez_compressed(path, t=clock[rr], tight=y)
        result['sha256'] = sha(path)
        return {}

    sparse = case == 'nov19'
    folder = '20261119T1200Z-asof' if sparse else 'run'
    opts = {} if sparse else dict(origin=start, end=end, warmup_days=7,
                                  conditional_observed_boundaries=True)
    tick = time.monotonic()
    with patch.object(driver, 'paired', paired), patch.object(operate, 'solver', tighter):
        actual = driver.run(base/'region', base/folder, base/'gauges.sqlite', 'own', 21,
                            dsstool=base/'runtime/dsstool', **opts)
    result['elapsed_s'] = time.monotonic() - tick
    for k in ('effective_inputs_sha256','observation_store_sha256','region_sha256','origin','end','held_out'):
        assert actual[k] == ref[k], k
    assert check(base) == source and 553 in calls
    result.update(water=actual['own_water_sha256'], calls=calls)
    dump(path.with_suffix('.json'), result)
    print(case, result['control']['flags'], result['tight']['flags'], calls, result['elapsed_s'])


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), sys.argv[2])

