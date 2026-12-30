"""Independent exact-clock comparison, ending where both forecast and solver have support."""
import json
from pathlib import Path
import sqlite3
from statistics import mean
import sys

import numpy as np
from memory import ARCHIVE, SITES, digest, readings
from evaluate import WINDOWS, metric

MODES = ('base','A','B','C')
PERIODS = {'all':(0,336), 'hour_1':(0,1), 'day_1':(0,24),
           'days_2_7':(24,168), 'days_8_14':(168,336)}


def pairs(folder, db, key):
    meta = json.loads((folder / (key+'.json')).read_bytes())
    issue = meta['issue']
    with np.load(folder/(key+'.npz')) as f:
        t = f['times']
        assert list(f['sites']) == list(SITES)
        assert np.all(np.diff(t)==900) and t[0] == issue + 900
        end = min(t[-1], issue + meta['full_h'] * 3600)
        meta['supported_h'] = float(end-issue)/3600
        result = {label:{} for label in PERIODS}
        for j,site in enumerate(SITES):
            rows = readings(db,site,issue-25*3600,end)
            prior = max((stamp for stamp in rows if stamp <= issue), default=None)
            target = np.array([a for a in rows if issue < a <= end])
            if len(target) < 48:
                continue
            idx = np.searchsorted(t,target)
            np.testing.assert_array_equal(t[idx],target)
            obs = np.array([rows[a][0] for a in target])
            errors = {name:f[name][idx,j].astype(float)-obs for name in MODES}
            if prior is not None:
                errors['hold'] = rows[prior][0] - obs
            for label,(a,b) in PERIODS.items():
                sel = (target-issue > a*3600) & (target-issue <= b*3600)
                if sel.any():
                    result[label][site] = {m:metric(diff[sel]) for m,diff in errors.items()}
    assert len(result['all']) >= 3
    return dict(meta=meta, metrics=result)


def summary(folder, dbfile):
    assert digest(dbfile) == ARCHIVE
    db = sqlite3.connect(dbfile.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    out = {k:pairs(folder,db,k) for k in WINDOWS}
    db.close()
    def balanced(label, paired=False):
        modes = (*MODES, 'hold') if paired else MODES
        dated = {}
        for k,case in out.items():
            records = [r for r in case['metrics'][label].values() if not paired or 'hold' in r]
            if records:
                dated[k] = {m:mean(r[m]['rmse'] for r in records) for m in modes}
        return dict(equal={m:mean(rec[m] for rec in dated.values()) for m in modes},
                    starts=dated,
                    n=sum(r['base']['n'] for case in out.values() for r in case['metrics'][label].values()
                          if not paired or 'hold' in r))
    by_time = {k:balanced(k) for k in PERIODS}
    shared = {k:balanced(k,True) for k in PERIODS}
    stations = {s:{m:mean(c['metrics']['all'][s][m]['rmse'] for c in out.values() if s in c['metrics']['all'])
                   for m in MODES} for s in SITES}
    checks = {}
    for m in MODES[1:]:
        base = by_time['all']
        gain = {k:v['base']-v[m] for k,v in base['starts'].items()}
        stable = all(sum(gain.values())-omitted > 0 for omitted in gain.values())
        n = sum(v>0 for v in gain.values())
        bad_site = max(s[m]/s['base'] for s in stations.values())
        bad_time = max(v['equal'][m]/v['equal']['base'] for v in by_time.values())
        passed = n>=4 and base['equal'][m]<base['equal']['base'] and stable and max(bad_site,bad_time)<=1.05
        checks[m] = dict(wins=n,stable=stable,worst_site=bad_site,worst_lead=bad_time,passed=passed)
    return dict(checks=checks,lead=by_time,common=shared,stations=stations,issues=out)


if __name__ == '__main__':
    print(json.dumps(summary(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
