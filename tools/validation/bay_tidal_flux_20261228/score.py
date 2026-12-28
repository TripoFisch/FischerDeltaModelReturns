"""Recompute matched scores and the predeclared screens from the compact evidence."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BANDS = ((0, 48), (48, 120), (120, 240), (240, 336), (312, 336), (0, 336))
PRIMARY = {'river': 'Old R at Bacon Island', 'marsh': 'FFFC1'}
LIMIT = 24


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data, check):
    content = json.dumps(data, allow_nan=False, indent=2, sort_keys=True) + '\n'
    if check:
        # Compare at stored precision, allowing normal rounding by other BLAS builds.
        def same(left, right):
            if isinstance(left, dict):
                assert left.keys() == right.keys()
                for k in left:
                    same(left[k], right[k])
            elif isinstance(left, list):
                assert len(left) == len(right)
                for a, b in zip(left, right):
                    same(a, b)
            elif isinstance(left, float):
                assert np.isclose(left, right, rtol=1e-10, atol=1e-10), (left, right)
            else:
                assert left == right
        same(data, json.loads(path.read_bytes()))
    else:
        path.write_text(content)


def pairs(area):
    for p in sorted(HERE.glob('?????-'+area+'.npz')):
        record = json.loads(p.with_suffix('.json').read_bytes())
        assert record['sha256'] == sha(p)
        warm, runs = record['warm'], record['runs']
        control = runs['control']
        assert control['supported'] == ('extend' in runs)
        with np.load(p, allow_pickle=False) as f:
            data = dict(f)
        assert np.array_equal(data['t'], np.arange(warm['origin']+900, warm['end']+1, 900))
        assert data['actual'].shape == (len(data['t']), len(control['stations']))
        for arm, r in runs.items():
            assert r['stations'] == control['stations'] and r['source'] == warm['state']
            assert r['supported'] == control['supported'] and r['targets'] == control['targets']
            assert r['start'] == control['start'] and r['minimum'] >= 0
            b = r['budget']
            assert abs(b['unaccounted']) < 1.e-6 * b['mass_start']
            assert abs(b['mass_start'] - r['before'] - r['added']) < 1.e-10 * r['before']
            assert abs(r['added']-r['start']['added']-r['fringe']['added']) < 1.e-10*r['before']
            assert data[arm].shape == data['actual'].shape and np.isfinite(data[arm]).all()
        yield warm, runs, data


def metric(delta):
    return dict(rms=float(np.sqrt(np.mean(delta**2))), mae=float(np.mean(abs(delta))),
                bias=float(np.mean(delta)))


def scores(runs, f, j, mask):
    use = mask & np.isfinite(f['actual'][:, j])
    count = int(use.sum())
    out = dict(n=count, eligible=count >= LIMIT)
    if count:
        actual = f['actual'][use, j]
        for arm in runs:
            out[arm] = metric(f[arm][use, j] - actual)
        for name, value in zip(('hold', 'mean'), f['baselines'][j][:2]):
            if np.isfinite(value):
                out[name] = metric(value-actual)
    return out


def assess(area):
    result = {}
    failed = []
    pooled = []
    for warm, runs, f in pairs(area):
        case = warm['case']
        age = (f['t']-warm['origin']) / 3600.
        stations = runs['control']['stations']
        table = {}
        for j, name in enumerate(stations):
            bands = {}
            for begin, end in BANDS:
                band = f'{begin}-{end}'
                r = scores(runs, f, j, (age > begin) & (age <= end))
                bands[band] = r
                if not r['eligible'] or 'extend' not in runs:
                    continue
                old, new = (r[a]['rms'] for a in ('control','extend'))
                if new > old*1.05:
                    failed.append([case, name, band, 'harm over 5%'])
                if 'hold' in r and old < r['hold']['rms'] <= new:
                    failed.append([case, name, band, 'lost hold win'])
                if name == PRIMARY[area] and band == '0-336':
                    if new > old:
                        failed.append([case, name, band, 'primary loss'])
                    valid = np.isfinite(f['actual'][:, j])
                    pooled.append(np.column_stack([f[a][valid,j] - f['actual'][valid,j]
                                                   for a in ('control','extend')]))
            table[name] = bands
            if j <= 2:
                r = bands['0-336']
                print(area, case, name, r['n'], [round(r[a]['rms'],5) if a in r else None
                      for a in ('control','extend','hold','mean')])
        result[case] = dict(stations=table, hours=float(age[-1]), supported='extend' in runs)
    all_errors = np.vstack(pooled)
    old, new = (metric(x) for x in all_errors.T)
    if len(pooled) < 2:
        failed.append(['fewer than two supported events'])
    if new['rms'] >= 0.95 * old['rms']:
        failed.append(['RMS gain too small'])
    if new['mae'] >= old['mae']:
        failed.append(['MAE did not improve'])
    print(area, len(pooled), old, new, len(failed), failed[:4])
    return dict(primary=PRIMARY[area], starts=len(pooled), n=len(all_errors), control=old,
                extend=new, reasons=failed, qualified=not failed, events=result)


if __name__ == '__main__':
    write(HERE/'scores.json', {a: assess(a) for a in PRIMARY}, '--check' in sys.argv)

