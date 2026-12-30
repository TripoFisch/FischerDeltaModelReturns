"""Audit the public tables independently of the water caches or gauge database."""
import json
from math import isclose
from pathlib import Path
from statistics import mean
import sys

SITES = ('MAL','RVB','BDL','HOL','OH4','TRN')
STARTS = {'08-19','09-03','09-18','10-03','10-18','11-02','11-19'}


def match(x,y):
    if not isclose(x,y,rel_tol=1e-10,abs_tol=1e-10):
        raise ValueError((x,y))


def validate(water,paths,closure):
    assert set(water['issues'])==set(paths['issues'])==STARTS
    masses,energies = [],[]
    for key,case in water['issues'].items():
        other = paths['issues'][key]
        a,b = case['meta'],other['meta']
        assert a['water']==b['water'] and a['origin']==b['issue']>b['cycle']
        assert a['heat']['control']['digest']==b['ledger']['base']['digest']
        assert a['heat']['control']['ledger']['analysis_J']==0.
        match(a['heat']['plus']['ledger']['analysis_J'],-a['heat']['minus']['ledger']['analysis_J'])
        for v in a['heat'].values():
            energies.append(v['ledger']['relative_error'])
        for v in b['ledger'].values():
            energies.append(v['budget']['relative_error'])
        for v in a['supply'].values():
            masses.append(v['balance']['relative_error'])
        for name,row in case['periods'].items():
            assert tuple(row['by_site'])==SITES
            for k,v in row['equal'].items():
                match(v,mean(s[k] for s in row['by_site'].values()))
            for s in row['by_site'].values():
                err = abs(sum(s[t] for t in ('initial','marine','drainage','other'))-1)
                assert err<=s['departure']+1e-10
        assert sum(z['quarters'] for z in case['periods'].values())==4*b['supported_h']
        for group in other['paths'].values():
            for site in group['by_site'].values():
                q = site['metrics']
                match(q['air']+q['drains'],q['joint'])
                assert abs(q['air'])<=q['absolute_air']+1e-10
                assert abs(q['drains'])<=q['absolute_drains']+1e-10
        for site,row in other['metrics']['all'].items():
            d = other['paths']['all']['by_site'][site]
            assert d['n']==row['base']['n']
            match(row['L']['bias']-row['base']['bias'],d['metrics']['joint'])
    for kind in ('lead','common'):
        for label,group in paths[kind].items():
            counts = 0
            scores = {k:[] for k in group['equal']}
            for key,issue in paths['issues'].items():
                rows = [s for s in issue['metrics'][label].values() if kind=='lead' or 'hold' in s]
                if not rows:
                    continue
                counts+=sum(s['base']['n'] for s in rows)
                for k,scores_k in scores.items():
                    scores_k.append(mean(s[k]['rmse'] for s in rows))
                    match(scores_k[-1],group['starts'][key][k])
            assert counts==group['n']
            for k,scores_k in scores.items():
                match(mean(scores_k),group['equal'][k])
    standard = water['issues']['09-18']['meta']
    assert standard['water']==closure['water']
    match(closure['runs']['tvd-van-leer']['partition']['peak'],standard['all_channels_partition_max'])
    for x in closure['runs'].values():
        for info in x['ledgers'].values():
            masses.append(info['balance']['relative_error'])
        assert x['nonadditive']['peak']<=x['partition']['peak']+x['constant']['peak']+1.e-10
    assert len(masses)==43 and len(energies)==49
    assert max(masses+energies)<1.e-7
    print(len(masses),'passive and',len(energies),'heat budgets, clock, controls and paired scores passed')


if __name__=='__main__':
    folder=Path(sys.argv[1])
    validate(*(json.loads((folder/(s+'.json')).read_bytes()) for s in ('water','paths','closure')))
