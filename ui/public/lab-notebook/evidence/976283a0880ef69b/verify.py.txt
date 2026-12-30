"""Score all post-issue values, including targets with no usable initialization."""
from pathlib import Path
from statistics import mean
import json
import sqlite3
import sys
from unittest.mock import patch

import evaluate
from memory import ARCHIVE, digest, REF

MODES = ('base', 'E', 'D', 'local')
LEADS = {'day_1':(0,1), 'days_2_7':(1,7), 'days_8_14':(7,14)}


def comparison(groups):
    result = {}
    common = {}
    for label in ('all', *LEADS):
        def rows(stations):
            if label == 'all':
                return [v[label] for v in stations.values()]
            return [v['parts'][label] for v in stations.values() if label in v['parts']]
        by_date = [rows(group['stations']) for group in groups.values()]
        result[label] = {m:mean(mean(row[m]['rmse'] for row in day) for day in by_date) for m in MODES}
        common[label] = {m:mean(mean(row[m]['rmse'] for row in day if 'hold' in row)
                               for day in by_date) for m in (*MODES, 'hold')}
    return result, common


def score(folder, archive):
    assert digest(archive) == ARCHIVE
    baseline = json.loads(REF.with_name('mixture.json').read_bytes())
    conn = sqlite3.connect(archive.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    try:
        with patch.object(evaluate, 'SEGMENTS', LEADS):
            cases = {k:evaluate.records(conn, folder, k, baseline, MODES) for k in evaluate.WINDOWS}
            table = evaluate.summary(cases, MODES)
    finally:
        conn.close()
    assert table['pooled']['base']['n'] == 43219
    overall, common = comparison(cases)
    checked = {}
    for key in evaluate.WINDOWS:
        data = json.loads((folder / (key+'.json')).read_bytes())
        checked[key] = data
        assert all(v.get('last', 0) <= data['issue'] for v in data['donors'].values())
    criteria = {}
    for m in MODES[1:]:
        summary = table['checks'][m]
        worst = max(r[m]/r['base'] for r in overall.values())
        limits = max(v[m]/v['base'] for v in table['site'].values())
        passed = (len(summary['wins']) >= 4 and summary['leave_one_stable'] and
                  max(worst, limits) <= 1.05 and table['equal'][m] < table['equal']['base'])
        criteria[m] = dict(worst_lead=worst, worst_station=limits, passed=passed)
    return dict(lead=overall, paired=common, criteria=criteria, review=table,
                verification=cases, initialization=checked)


if __name__ == '__main__':
    print(json.dumps(score(*map(Path,sys.argv[1:])), indent=2, allow_nan=False))
