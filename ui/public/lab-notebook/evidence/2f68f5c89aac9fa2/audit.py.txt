"""Independently rebuild coverage, equal-weight water scores and signed heat totals."""
import json
from math import isclose
from pathlib import Path
from statistics import mean
import sys


def close(x,y):
    if not isclose(x,y,rel_tol=1e-10,abs_tol=1e-9):
        raise ValueError((x,y))


def verify(record, baseline):
    issues = record['issues']
    assert list(issues)==list(baseline['issues']) and len(issues)==6
    for key,case in issues.items():
        old = baseline['issues'][key]
        for field in ('issue','cycle','supported_h'):
            assert case['meta'][field]==old['meta'][field]
        assert case['meta']['cycle']<case['meta']['issue']
        assert 332 <= case['meta']['supported_h'] <= 334
        sections = case['metrics']
        for label,stations in sections.items():
            previous = old['metrics'][label]
            assert stations.keys()==previous.keys()
            for name,row in stations.items():
                for mode in ('base','A','C','hold'):
                    if mode in row or mode in ('base','A','hold'):
                        assert row.get(mode)==previous[name].get(mode)
                assert len({r['n'] for r in row.values()})==1
                if label=='all':
                    assert row['base']['n']>=48
                    n = sum(sections[p].get(name,{}).get('base',{}).get('n',0)
                            for p in ('day_1','days_2_7','days_8_14'))
                    assert n==row['base']['n']
    for subset in ('lead','common'):
        for label,data in record[subset].items():
            def eligible(case):
                return [s for s in case['metrics'][label].values() if subset=='lead' or 'hold' in s]
            rows = {k:eligible(v) for k,v in issues.items() if eligible(v)}
            assert set(rows)==set(data['starts'])
            assert data['n']==sum(s['base']['n'] for v in rows.values() for s in v)
            for mode,value in data['equal'].items():
                scores = []
                for key,sites in rows.items():
                    scores.append(mean(s[mode]['rmse'] for s in sites))
                    close(scores[-1],data['starts'][key][mode])
                close(mean(scores),value)


def main(folder):
    def load(stem):
        return json.loads((folder/(stem+'.json')).read_bytes())
    original = load('paired')
    for name in ('paired','combined','deficit','local'):
        data = load(name)
        verify(data,original)
        print(name,data['lead']['all']['n'],data['common']['all']['n'])
    flux = load('flux')
    for coverage,overall in flux['overall'].items():
        values = [v[coverage] for v in flux['issues'].values()]
        for k in ('hours','samples'):
            assert overall[k]==sum(r[k] for r in values)
        for mode in ('base','A','C'):
            for row in values+[overall]:
                v = row[mode]
                close(v['signed'],sum(v[k] for k in ('air_temperature','wind_speed','dew_point','cloud_cover')))
                assert v['absolute']>=abs(v['signed'])-1.e-9
            close(mean(v[mode]['signed'] for v in values),overall[mode]['signed'])
    print('Matched controls, windows, station weights and heat attribution passed.')


if __name__=='__main__':
    main(Path(sys.argv[1]))
