"""Compare on matched stations and times. A station gets one vote per start."""
import json
from pathlib import Path
from statistics import mean
import sys

DAYS = ('08-19', '09-03', '10-03', '10-18', '11-02', '11-19')
GROUPS = ('all', 'day1', 'days2_7', 'days8_14')


def score(path):
    raw = {key: json.loads((path / (key + '.json')).read_bytes()) for key in DAYS}
    runs = {k: v['runs'] for k, v in raw.items()}
    assert all(len(r) == 5 for r in runs.values())
    for r in runs.values():
        for label in GROUPS:
            coverage = lambda m: {s: v['n'] for s, v in r[m][label].items()}
            assert coverage('control') == coverage('A') == coverage('B') == coverage('C')
            assert coverage('hold').items() <= coverage('control').items()
    def equal(r, mode, label='all', common=False):
        support = r['hold' if common else mode][label]
        return mean(r[mode][label][s]['rmse'] for s in support)
    sites = sorted({s for r in runs.values() for s in r['control']['all']})
    results = {}
    for mode in ('control', 'A', 'B', 'C', 'hold'):
        report = results[mode] = {}
        report['common'] = {label: mean(equal(r, mode, label, True) for r in runs.values()) for label in GROUPS}
        if mode == 'hold':
            break
        report['by_lead'] = {label: mean(equal(r, mode, label) for r in runs.values()) for label in GROUPS}
        report['by_day'] = {k: equal(r, mode) for k, r in runs.items()}
        report['by_site'] = {s: mean(r[mode]['all'][s]['rmse'] for r in runs.values()
                                    if s in r[mode]['all']) for s in sites}
        report['matches'] = sum(v['n'] for r in runs.values() for v in r[mode]['all'].values())
        assert report['matches'] == 43219
        if mode == 'control':
            continue
        ctrl = results['control']
        report['wins'] = sum(value < ctrl['by_day'][k] for k, value in report['by_day'].items())
        report['worst_ratio'] = max(value / ctrl[field][k] for field in ('by_lead', 'by_site')
                                    for k, value in report[field].items())
        report['passed'] = (report['wins'] >= 4 and report['by_lead']['all'] < ctrl['by_lead']['all']
                            and report['worst_ratio'] <= 1.05)
        report['max_budget'] = max(r[mode]['budget'][k] for r in runs.values()
                                   for k in ('relative_error', 'combined_relative', 'bed_relative'))
    return {'summary': results, 'by_issue': raw}


if __name__ == '__main__':
    print(json.dumps(score(Path(sys.argv[1])), indent=2, allow_nan=False))
