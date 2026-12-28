"""Prepare the historical Sturgeon water and a private restart shared by all arms."""
from pathlib import Path
from unittest.mock import patch
import hashlib
import json
import pickle
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / "bay_marsh_restart_20261228"
sys.path.insert(0, str(PRIOR))
import solve
from initialize import SPEC, FILES, SITES

driver = solve.driver
qd = driver.qual_driver
sha = driver.file_digest
CASES = ("sep03", "oct03", "nov02", "nov19")


def record_for(case):
    assert case in CASES
    if case == 'nov19':
        return HERE.parent / 'bay_marsh_20261227/november.json'
    return HERE.parent / 'bay_seasons_20261227' / (case + '.json')


def check(base):
    manifest = json.loads((base / 'materialization.json').read_bytes())
    assert len(manifest['files']) == 53
    for name, meta in manifest['files'].items():
        f = base / name
        assert f.resolve().is_relative_to(base) and f.stat().st_size == meta['bytes']
        assert sha(f) == meta['sha256'], name
    return manifest['package_manifest_sha256']


def means(tr):
    net = tr.net
    v = np.bincount(net.channel_of, tr.v, len(net.n))
    m = np.bincount(net.channel_of, tr.c * tr.v, len(net.n))
    return np.divide(m, v, out=np.zeros_like(m), where=v > 0)


def dump(path, data):
    path.write_text(json.dumps(data, allow_nan=False, indent=2, sort_keys=True) + '\n')


def prepare(base, case):
    pkg = check(base)
    record = record_for(case)
    historical = json.loads(record.read_bytes())
    control = historical.get('control', historical)['pairing']
    path = Path(case + '.cache')
    assert not path.exists()
    start, end = historical['origin'], historical['end']
    meta = dict(case=case, package=pkg, origin=start, end=end, sources={
        f.name: sha(f) for f in [record, Path(__file__), SPEC, Path(driver.__file__), Path(qd.__file__)]})

    def paired(water, src, grid, first, last, initial, origin, settings, given, held, analysis, verify):
        assert grid.dt == 300 and len(grid.channel_ids) == 553 and len(held) == 8
        assert origin == start and driver.state_digest(initial) == control['initial_state_sha256']
        clock = grid.t0 + grid.dt * np.arange(last + 1)
        issue = qd.record_of(grid, origin)
        assert clock[issue] == origin and clock[-1] == end
        begin = issue - 300
        branch = control['branch_record']
        assert first < min(branch, begin)
        prior = np.full((301, len(grid.channel_ids)), np.nan)

        def observe(i, tr, *_):
            if i == branch:
                meta['branch'] = driver.state_digest(tr)
                assert meta['branch'] == control['branch_state_sha256']
            if i >= begin:
                prior[i-begin] = means(tr)

        _, _, tr, _ = qd.run(water, src, grid, first, issue, [], every=last + 1,
                             start=solve.snapshot(initial), tally=observe)
        assert np.isfinite(prior).all() and 'branch' in meta
        meta['state'] = driver.state_digest(tr)
        meta['issue'] = int(issue)
        meta['names'] = [p[0] for p in given + held]
        # Never expose verification arrays to the initialization code.
        np.savez_compressed(case + '-truth.npz', time=clock, values=verify)
        with path.open('xb') as out:
            pickle.dump((water, src, grid, issue, last, tr, clock, given, held, prior,
                         analysis[begin:issue+1].copy()), out, protocol=5)
        return {}

    sparse = case == 'nov19'
    folder = '20261119T1200Z-asof' if sparse else 'run'
    opts = {} if sparse else dict(origin=start, end=end, warmup_days=7,
                                  conditional_observed_boundaries=True)
    with patch.object(driver, 'paired', paired):
        actual = driver.run(base/'region', base/folder, base/'gauges.sqlite', 'own', 21,
                            dsstool=base/'runtime/dsstool', **opts)
    for k in ('own_water_sha256', 'effective_inputs_sha256', 'observation_store_sha256',
              'region_sha256', 'origin', 'end', 'held_out'):
        assert actual[k] == historical[k], k
    meta.update(water=actual['own_water_sha256'], cache=sha(path),
                truth=sha(case + '-truth.npz'))
    assert check(base) == pkg
    dump(Path(case + '-warm.json'), meta)
    print(case, pkg, meta['state'], path.stat().st_size)


def load(case):
    """Only open the local temporary file made by prepare in this private run."""
    path = Path(case + '.cache')
    info = json.loads(Path(case + '-warm.json').read_bytes())
    assert path.resolve().parent == Path.cwd() and sha(path) == info['cache']
    with path.open('rb') as f:
        data = pickle.load(f)
    assert driver.state_digest(data[5]) == info['state']
    return data


if __name__ == '__main__':
    prepare(Path(sys.argv[1]).resolve(), sys.argv[2])

