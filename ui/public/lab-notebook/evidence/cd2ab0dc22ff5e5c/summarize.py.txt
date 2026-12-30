"""Evaluate the water and heat counterfactuals without reading a validation archive."""
import json
from pathlib import Path
import sys

import numpy as np
from trace_heat import SITES, KEYS, TAGS, MODES

BANDS = {'day_one':(0,24),'days_two_to_seven':(24,168),'week_two':(168,336)}
WEST = tuple(SITES[:3])
EAST = tuple(SITES[3:])


def average(values):
    return {k:float(np.mean([v[k] for v in values])) for k in values[0]}


def report(folder):
    cases = {}
    for key in KEYS:
        meta = json.loads((folder/(key+'.json')).read_bytes())
        end = 332 if key=='11-19' else 334
        assert meta['sites']==list(SITES)
        with np.load(folder/(key+'.npz')) as f:
            assert list(f['sites'])==list(SITES)
            h = (f['times']-meta['origin'])/3600
            assert h[0]==0.25 and h[-1]>=end and np.all(np.diff(h)==0.25)
            keep = h<=end
            series = {k:f[k][keep] for k in TAGS}
            series.update(sensitivity=((f['plus']-f['minus'])/2)[keep],
                          asymmetry=(abs((f['plus']+f['minus'])/2-f['control']))[keep],
                          departure=abs(sum(series.values())-1.))
            h = h[keep]
        rows = {}
        for name,(a,b) in BANDS.items():
            pick = (h>a)&(h<=b)
            assert int(pick.sum())==4*(min(end,b)-a)
            values = {k:np.mean(v[pick],axis=0) for k,v in series.items()}
            sites = {site:{k:float(v[j]) for k,v in values.items()} for j,site in enumerate(SITES)}
            rows[name] = dict(quarters=int(pick.sum()),by_site=sites,
                west=average([sites[s] for s in WEST]),east=average([sites[s] for s in EAST]),
                equal=average(list(sites.values())))
        cases[key] = dict(meta=meta,periods=rows)
    summary = {}
    for name in BANDS:
        records = [v['periods'][name] for v in cases.values()]
        summary[name] = {k:average([r[k] for r in records]) for k in ('west','east','equal')}
        summary[name]['sites'] = {s:average([r['by_site'][s] for r in records]) for s in SITES}
    meta = [c['meta'] for c in cases.values()]
    week = [v['periods']['week_two'] for v in cases.values()]
    checks = dict(
        slower_heat_loss=sum(v['equal']['sensitivity']>=v['equal']['initial'] for v in week),
        east_retains_more=sum(v['east']['initial']>v['west']['initial'] for v in week),
        largest_asymmetry=max(r['asymmetry'] for c in cases.values() for b in c['periods'].values()
                              for r in b['by_site'].values()),
        min_fraction=min(v['supply'][k]['min'] for v in meta for k in TAGS),
        max_fraction=max(v['supply'][k]['max'] for v in meta for k in TAGS),
        max_partition=max(v['all_channels_partition_max'] for v in meta),
        max_site_partition=max(v['six_sites_partition_max'] for v in meta),
        mass=max(v['supply'][k]['balance']['relative_error'] for v in meta for k in TAGS),
        energy=max(v['heat'][k]['ledger']['relative_error'] for v in meta for k in MODES))
    checks.update(heat_decays=checks['slower_heat_loss']<=1 and checks['largest_asymmetry']<0.05,
                  east_water=checks['east_retains_more']>=6,
                  partition=checks['max_partition']<=0.01 and checks['min_fraction']>=-1.e-7
                  and checks['max_fraction']<=1.+1.e-7)
    assert max(checks['mass'],checks['energy'])<1.e-7
    return dict(controls=checks,summary=summary,issues=cases)


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2,allow_nan=False))
