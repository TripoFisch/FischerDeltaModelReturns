"""Summarize fixed-window diagnostics without treating adjacent readings as independent."""
import json
from pathlib import Path
import sys

import numpy as np


def roll(cases, field, candidate):
    keep = {k:r[field]['scores'] for k,r in cases.items() if r[field]['eligible']}
    if not keep:
        return {'windows':0, 'pass':False}
    sites = sorted(set().union(*(r['mean']['stations'] for r in keep.values())))
    def mean(x):
        return float(np.mean(list(x)))
    def over(key):
        return mean(r[key]['equal'] for r in keep.values())
    def station(key, site):
        return mean(r[key]['stations'][site]['rmse'] for r in keep.values() if site in r[key]['stations'])
    ratio = {s:station(candidate,s)/station('mean',s) for s in sites}
    wins = sum(r[candidate]['equal'] < r['mean']['equal'] for r in keep.values())
    ok = len(keep)>=3 and wins>len(keep)/2 and over(candidate)<over('mean') and max(ratio.values())<=1.05
    held = [r['hold']['equal'] for r in keep.values() if 'hold' in r and
            set(r['hold']['stations']) == set(r['mean']['stations'])]
    return dict(windows=len(keep), wins=wins, control=over('mean'), trial=over(candidate),
                hold=mean(held) if len(held)==len(keep) else None,
                per_site_ratio=ratio, passed=ok, matches=sum(
                    v['n'] for r in keep.values() for v in r['mean']['stations'].values()))


def aggregate(work):
    cases = {k:json.loads((work/k/'transfer.json').read_bytes())
             for k in ('08-19','09-03','10-03','10-18','11-02')}
    return dict(cases=cases,
                summary={k:roll(cases, 'temperature',k) for k in
                         ('cycle','damped-cycle','neutral-cycle','lake-cycle')} | {'linear':roll(cases,'ssc','linear')})


if __name__ == '__main__':
    result=aggregate(Path(sys.argv[1]))
    print(json.dumps(result, indent=2, allow_nan=False))
