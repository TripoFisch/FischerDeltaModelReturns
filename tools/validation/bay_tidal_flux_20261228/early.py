"""Reconstruct the 25-hour branch. Keep only its digest in public evidence."""
from pathlib import Path
from unittest.mock import patch
import json
import pickle
import sys

from warm import driver, check, qd, dump, sha, record_for, solve
from replay import water_check


def save(base, case):
    info = json.loads(Path(case+'-warm.json').read_bytes())
    ref = json.loads(record_for(case).read_bytes())
    assert check(base) == info['package']
    path = Path(case+'-pre.cache')
    assert not path.exists()
    start, end = ref['origin'], ref['end']
    result = {}

    def branch(water, src, grid, first, last, initial, origin, settings, given, held, analysis, verify):
        assert origin == start and grid.dt == 300
        assert len(grid.channel_ids) == 553
        issue = qd.record_of(grid, origin)
        assert issue == info['issue']
        water_check(water, info)
        assert driver.state_digest(initial) == ref.get('control', ref)['pairing']['initial_state_sha256']
        offset = ref.get('control', ref)['pairing']['branch_record']

        def observe(r, tr, *_):
            if r == offset:
                assert driver.state_digest(tr) == info['branch']
            if r == issue-300:
                result['pre'] = driver.state_digest(tr)
                with path.open('xb') as stream:
                    pickle.dump(tr, stream, protocol=5)

        _, _, tr, _ = qd.run(water, src, grid, first, issue, [], every=last+1,
                             start=solve.snapshot(initial), tally=observe)
        assert driver.state_digest(tr) == info['state']
        assert driver.array_digest(analysis[issue-300:issue+1]) == result['obs']
        return {}

    import warm
    data = warm.load(case)
    result['obs'] = driver.array_digest(data[-1])
    del data
    sparse = case == 'nov19'
    folder = '20261119T1200Z-asof' if sparse else 'run'
    opts = {} if sparse else dict(origin=start, end=end, warmup_days=7,
                                  conditional_observed_boundaries=True)
    with patch.object(driver, 'paired', branch):
        actual = driver.run(base/'region', base/folder, base/'gauges.sqlite', 'own',21,
                            dsstool=base/'runtime/dsstool', **opts)
    for k in ('own_water_sha256','effective_inputs_sha256','observation_store_sha256',
              'region_sha256','origin','end','held_out'):
        assert actual[k] == ref[k]
    assert check(base) == info['package']
    result.update(cache=sha(path), case=case, original=info['state'])
    dump(Path(case+'-pre.json'), result)
    print(case, result['pre'])


if __name__ == '__main__':
    save(Path(sys.argv[1]).resolve(), sys.argv[2])

