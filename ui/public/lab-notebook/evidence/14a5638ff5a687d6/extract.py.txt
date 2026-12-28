"""Freeze only the simulated outputs and matched scoring observations, never restarts."""
from pathlib import Path
import json
import shutil
import numpy as np
from fdmr_plugins.salinity import from_conductance
from warm import HERE, CASES, load, sha, dump

RESERVE = HERE.parent / 'bay_mallard_sensors_20261228/rushgauge.npz'
ALIAS = {'OH4': 'Old R at Highway 4', 'VCU': 'Victoria Canal near Byron'}


def pair_guide(t, y, issue, times):
    """Require exact timestamps. The reference mean uses the same hourly rule as branch_score."""
    mask = np.isfinite(y)
    t, y = t[mask], y[mask]
    assert np.all(np.diff(t) > 0)
    lookup = dict(zip(t, y))
    matched = np.array([lookup.get(x, np.nan) for x in times])
    recent = (t <= issue) & (t > issue-90000)
    pre = y[recent & (t >= issue-21600)]
    hour = recent & (t % 3600 == 0)
    obs = y[hour]
    mean = np.mean(obs) if len(obs) >= 23 and issue - t[hour][-1] <= 10800 else np.nan
    return matched, [pre[-1] if len(pre) else np.nan, mean, len(pre), len(obs)]


def extract(case, area, grid):
    tag = case+'-'+area
    info = json.loads(Path(case+'-warm.json').read_bytes())
    raw = Path(case+'-truth.npz')
    assert sha(raw) == info['truth']
    record = dict(warm=info, runs={}, area=area)
    out = {}
    for arm in ('control', 'extend'):
        path = Path(tag+'-'+arm+'.npz')
        meta = json.loads(path.with_suffix('.json').read_bytes())
        assert meta['sha256'] == sha(path) and meta['source'] == info['state']
        assert meta['area'] == area and meta['case'] == case
        record['runs'][arm] = meta
        if arm == 'control':
            with np.load(path, allow_pickle=False) as f:
                out.update({k: f[k] for k in f.files if k != 'predicted'})
            # Track which junctions also have channels outside the control volume.
            n = len(grid.channel_ids)
            ids = set(sum(meta['targets'].values(), []))
            out['outside'] = np.array(sorted({int(grid.node_ids[node])
                for i, node in enumerate(grid.net.end_node) if grid.channel_ids[i % n] not in ids
                and grid.node_ids[node] in out['ports'][:, 1].tolist()}))
        with np.load(path, allow_pickle=False) as f:
            assert np.array_equal(out['t'], f['t'])
            y = f['predicted'].copy()
            if area == 'marsh':
                for j in (0, 1):
                    y[:, j] = from_conductance(y[:, j])
            out[arm] = y
        if not meta['supported']:
            break

    target, methods = [], []
    with np.load(RESERVE, allow_pickle=False) as reserve, np.load(raw, allow_pickle=False) as values:
        for s in meta['stations']:
            if s in ('FFFC1', 'RYEC1'):
                t, y, _ = reserve[s+'_salinity'].T
                record['reserve_sha256'] = sha(RESERVE)
            else:
                t = values['time']
                y = values['values'][:, info['names'].index(ALIAS.get(s, s))]
            measured, options = pair_guide(t, y, info['origin'], out['t'])
            target.append(measured)
            methods.append(options)
    final = HERE / (tag+'.npz')
    np.savez_compressed(final, **out, actual=np.array(target).T, baselines=np.array(methods))
    record['sha256'] = sha(final)
    dump(final.with_suffix('.json'), record)
    print(tag, final.stat().st_size, len(out['outside']))


if __name__ == '__main__':
    for case in CASES:
        grid = load(case)[2]
        extract(case, 'river', grid)
        if case in ('nov02', 'nov19'):
            extract(case, 'marsh', grid)
    shutil.copyfile('isolation.json', HERE / 'isolation.json')

