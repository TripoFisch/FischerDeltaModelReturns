"""Execute the frozen Gate spatial/view ladder on every retained eligible cell."""
import gzip
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from ladder_ops import PRIOR, Ladder


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def between(a, b, fraction):
    out = np.full_like(a, np.nan, dtype=float)
    ok = np.isfinite(a).all(axis=-1) & np.isfinite(b).all(axis=-1)
    out[ok] = (1 - fraction) * a[ok] + fraction * b[ok]
    return out


def run(root):
    out = root / 'evidence'
    with gzip.open(PRIOR / 'evidence' / 'profiles.json.gz', 'rt') as stream:
        profiles = json.load(stream)
    inventory = json.loads((PRIOR / 'evidence' / 'inventory.json').read_text())
    block_receipts = {r['member']: r for r in json.loads((PRIOR / 'public' / 'pair-block-manifest.json').read_text())}
    ladder = Ladder(root, profiles)
    witnesses = []
    totals = Counter()
    transects = []
    native_max = 0.
    for transect in inventory['transects']:
        path = PRIOR / 'evidence' / transect['pair_file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == block_receipts[path.name]['sha256']
        with np.load(path, allow_pickle=False) as z:
            old = {k: z[k] for k in ('profile', 'depth', 'interval', 'obs', 'percent_good', 'predictions')}
        n = len(old['profile'])
        prediction = np.full((n, 4, 2), np.nan)
        prediction[:, :2] = old['predictions'][:, :2]
        status = np.full((n, 2), 1, np.uint8)
        unique, start, sizes = np.unique(old['profile'], return_index=True, return_counts=True)
        view_profiles, view_obs, view_model, view_native, coverage, full_views = [], [], [], [], [], []
        view_obs100, view_model100, view_native100, coverage100 = [], [], [], []
        counts = Counter()
        for pid, at, size in zip(unique, start, sizes):
            pid = int(pid)
            rows = slice(at, at + size)
            p = profiles[pid]
            t = p['timestamp']
            hour = math.floor(t / 3600) * 3600
            fraction = (t - hour) / 3600
            keep = pid % 200 == 0 or pid == transect['first_profile']
            low = ladder.at_hour(hour, pid, old['interval'][rows], old['obs'][rows], old['percent_good'][rows], keep)
            high = ladder.at_hour(hour + 3600, pid, old['interval'][rows], old['obs'][rows], old['percent_good'][rows], keep)
            counts['profiles_with_finite_observations'] += 1
            for k, name in enumerate(('physical', 'sigma')):
                values = between(low[name], high[name], fraction)
                prediction[rows, k + 2] = values
                supported = np.isfinite(values).all(axis=1)
                status[rows, k] = np.where(supported, 0, 1 if low['status'] == high['status'] == 'supported' else 2)
                counts[name + '_supported_cells'] += int(supported.sum())
                counts[name + '_unsupported_cells'] += int((~supported).sum())
            computed_native = between(low['native_check'], high['native_check'], fraction)
            existing_native = old['predictions'][rows, 0]
            if low['status'] == high['status'] == 'supported':
                assert np.array_equal(np.isfinite(computed_native), np.isfinite(existing_native))
                finite = np.isfinite(computed_native)
                native_max = max(native_max, float(np.abs(computed_native[finite] - existing_native[finite]).max(initial=0)))
                assert native_max < 1e-10
            else:
                counts['profile_support:' + low['status'] + '/' + high['status']] += 1
            view_profiles.append(pid)
            full_views.append(between(low['full_view'], high['full_view'], fraction))
            for name, obs_rows, model_rows, native_rows, coverage_rows in (
                    ('view', view_obs, view_model, view_native, coverage),
                    ('view100', view_obs100, view_model100, view_native100, coverage100)):
                a, b = low[name], high[name]
                if a is None or b is None:
                    obs_rows.append(np.full((3, 2), np.nan))
                    model_rows.append(np.full((3, 2), np.nan))
                    native_rows.append(np.full((3, 2), np.nan))
                    coverage_rows.append(np.zeros((3, 2)))
                else:
                    obs_rows.append(between(a['obs'], b['obs'], fraction))
                    model_rows.append(between(a['model'], b['model'], fraction))
                    native_rows.append(between(a['native'], b['native'], fraction))
                    coverage_rows.append(np.stack((a['coverage'], b['coverage']), axis=1))
            if keep:
                witnesses.append({'profile': pid, 'transect': transect['transect'], 'point': p['point'], 'timestamp': t, 'fraction': fraction,
                                  'low': low['witness'], 'high': high['witness']})
        payload = {k: old[k] for k in ('profile', 'depth', 'interval', 'obs', 'percent_good')}
        payload.update(predictions=prediction, status=status, view_profile=np.asarray(view_profiles, np.int32),
                       view_obs=np.asarray(view_obs), view_model=np.asarray(view_model), view_native=np.asarray(view_native), view_coverage=np.asarray(coverage),
                       view_obs100=np.asarray(view_obs100), view_model100=np.asarray(view_model100), view_native100=np.asarray(view_native100), view_coverage100=np.asarray(coverage100),
                       full_published_views=np.asarray(full_views))
        filename = f'ladder-pairs-{transect["transect"]:02d}.npz'
        np.savez_compressed(out / filename, **payload)
        assert (out / filename).stat().st_size < 8_000_000
        row = {'transect': transect['transect'], 'member': transect['member'], 'pair_file': filename, 'input_sha256': block_receipts[path.name]['sha256'],
               'finite_measured_cells': n, 'counts': dict(counts)}
        transects.append(row)
        totals.update(counts)
        print(json.dumps(row), flush=True)
    with gzip.open(out / 'operator-witnesses.json.gz', 'wt') as stream:
        json.dump(witnesses, stream, allow_nan=False)
    save(out / 'inventory.json', {'cell_branches': ['native', 'uniform_native', 'physical_first_patch', 'sigma_first_patch'],
                                 'view_branches': ['mean', 'surface', 'bed'], 'input_counts': inventory['counts'], 'profile_count': len(profiles),
                                 'counts': dict(totals), 'transects': transects, 'locator_audit': ladder.locator_audit,
                                 'native_operator_max_difference': native_max, 'witness_profiles': len(witnesses)})
    save(out / 'hour-audit.json', ladder.audit)
    save(out / 'execution-source-hashes.json', {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (root / 'source').glob('*.py')})
    print('Completed all frozen cell and view-support operators.', flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
