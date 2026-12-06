import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
SPEC = importlib.util.spec_from_file_location('live_salinity_verifier', HERE / 'verify.py')
v = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(v)
OLD = HERE.parent / 'salinity_prospective_contest'
PLAN = v.read(HERE / 'plan.json')
ORIGIN = PLAN['origin']


def row(value=500, stamp='2026-12-5 19:15', flag=' ', site='OBI'):
    return {'stationId': site, 'SENSOR_NUM': 100, 'durCode': 'E', 'units': 'uS/cm',
            'date': stamp, 'obsDate': stamp, 'value': value, 'dataFlag': flag}


def normalize(rows):
    return v.normalize(json.dumps(rows).encode(), PLAN['sites'], ORIGIN, ORIGIN + 1800,
                       ORIGIN + 1900, np.array([ORIGIN + 900, ORIGIN + 1800]))


def test_future_request_and_provider_rows_refused():
    with pytest.raises(ValueError, match='unelapsed'):
        v.endpoint(ORIGIN, ORIGIN + 3600, ORIGIN + 1800)
    with pytest.raises(ValueError, match='outside elapsed'):
        normalize([row(stamp='2026-12-5 19:45')])


def test_flags_range_duplicate_and_exact_support():
    observed, normalized, qa = normalize([row(), row(), row(800), row(800, site='MDM', flag='P'),
        row(-1, site='PPT'), row(500, site='PCT', stamp='2026-12-5 19:20'), row(321, site='CSE')])
    assert np.isfinite(observed).sum() == 1
    assert observed[0, 4] == 321
    assert qa['OBI'] == {'conflicting_duplicate': 3}
    assert qa['MDM'] == {'flagged': 1}
    assert qa['PPT'] == {'missing_or_out_of_range': 1}
    assert qa['PCT'] == {'not_exact_target': 1}
    assert all(r['received_at'] == ORIGIN + 1900 for r in normalized)


def test_revisions_keep_values_flags_and_withdrawals():
    _, old, _ = normalize([row(500), row(300, site='MDM')])
    _, new, _ = normalize([row(501, flag='P'), row(600, site='CSE')])
    changes = v.revisions(old, new)
    assert {r['kind'] for r in changes} == {'added', 'changed', 'withdrawn'}
    changed = next(r for r in changes if r['kind'] == 'changed')
    assert changed['previous'][0]['value'] == 500
    assert changed['current'][0]['flag'] == 'P'


def execute(tmp_path, fetcher, **kwargs):
    return v.run(tmp_path, OLD / 'evidence', OLD / 'methods.py', HERE / 'plan.json',
                 now=ORIGIN + 3600, fetcher=fetcher, **kwargs)


def response(url):
    return json.dumps([row()]).encode(), {'url': url, 'request_started': ORIGIN + 3600,
        'received_at': ORIGIN + 3601, 'http_status': 200, 'headers': {}}


def test_full_real_frozen_contract_idempotence_and_tamper(tmp_path):
    first = execute(tmp_path, response)
    assert first['accepted_observations'] == 1
    assert set(first['versions']) == set(PLAN['baseline_versions'])
    assert first['elapsed_target_times'] == 4
    assert first['pending_target_times'] == 1264
    def no_fetch(url):
        pytest.fail('idempotent retry fetched again')
    again = execute(tmp_path, no_fetch)
    assert again['status'] == 'already_complete'
    assert again['versions'] == first['versions']
    raw = next(tmp_path.glob('*/attempt-001/raw.json'))
    raw.write_text('[]')
    with pytest.raises(ValueError, match='artifact changed'):
        execute(tmp_path, no_fetch)


def test_failed_capture_can_resume_without_overwrite(tmp_path):
    def fail(url):
        raise TimeoutError('test provider timeout')
    with pytest.raises(TimeoutError):
        execute(tmp_path, fail)
    failed = next(tmp_path.glob('*/attempt-001/failure.json'))
    before = failed.read_bytes()
    result = execute(tmp_path, response)
    assert result['status'] == 'completed'
    assert failed.read_bytes() == before
    assert list(tmp_path.glob('*/attempt-002/summary.json'))


def test_future_cutoff_expiry_and_input_mutation(tmp_path):
    def no_fetch(url):
        pytest.fail('forbidden request reached network')
    with pytest.raises(ValueError, match='unelapsed'):
        execute(tmp_path, no_fetch, cutoff=ORIGIN + 7200)
    result = v.run(tmp_path, OLD / 'evidence', OLD / 'methods.py', HERE / 'plan.json',
                   now=PLAN['stop_after'], fetcher=no_fetch)
    assert result['status'] == 'expired'
    bad = dict(PLAN, prediction_sha256='0' * 64)
    with pytest.raises(ValueError, match='frozen input hash changed'):
        v.load_frozen(OLD / 'evidence', OLD / 'methods.py', bad)


def test_independent_scalar_mask_and_harms(tmp_path):
    result = execute(tmp_path, response)
    folder = next(tmp_path.glob('*/attempt-001'))
    with np.load(OLD / 'evidence/prospective-results-s5/retrospective.npz') as archive:
        physical = {k: archive[k][0, 0] for k in v.BRANCHES}
    for version in PLAN['baseline_versions']:
        scored = v.read(folder / (version + '.json'))
        with np.load(folder / 'support.npz') as archive:
            mask = archive[version]
        assert scored['common_pairs'] == int(mask.sum())
        assert not mask[1:].any()
        if mask[0, 0]:
            for branch, prediction in physical.items():
                assert result['versions'][version]['all'][branch]['mae'] == abs(prediction - 500)
            for harm in scored['harms']:
                panel = next(p for p in scored['panels'] if p['group'] == harm['group'] and p['lead'] == harm['lead'])
                assert harm['mae_increase'] == panel['scores'][harm['branch']]['mae'] - panel['scores'][harm['control']]['mae']


@pytest.mark.parametrize('interrupted', [False, True])
@pytest.mark.parametrize('changed', ['qa', 'code'])
def test_cross_hour_version_change_refused_before_network(tmp_path, monkeypatch, interrupted, changed):
    root = tmp_path / 'captures'
    if interrupted:
        def fail(url):
            raise TimeoutError('retained interrupted attempt')
        with pytest.raises(TimeoutError):
            execute(root, fail)
    else:
        execute(root, response)
    # Exercise an older version root that has attempts but no root-wide registry.
    (root / 'identity.json').unlink()
    before = {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*.json')}
    plan_path = HERE / 'plan.json'
    if changed == 'qa':
        plan_path = tmp_path / 'different-qa-plan.json'
        plan_path.write_text(json.dumps(dict(PLAN, qa_version='different_v2')))
    else:
        original_sha = v.sha
        monkeypatch.setattr(v, 'sha', lambda path: '0' * 64 if Path(path) == HERE / 'verify.py' else original_sha(path))
    def no_fetch(url):
        pytest.fail('different version reached network')
    with pytest.raises(ValueError, match='another identity'):
        v.run(root, OLD / 'evidence', OLD / 'methods.py', plan_path,
              now=ORIGIN + 7200, fetcher=no_fetch)
    assert {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*.json')} == before
