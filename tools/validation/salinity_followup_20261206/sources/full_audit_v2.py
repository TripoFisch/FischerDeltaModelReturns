"""V2 scalar audit: unchanged metrics; exact published harm rows and explicit numerical ties.

Original full_audit.py remains frozen. No score, forecast or positivity rule changes.
"""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np

NAMES = ('free', 'once_initialized', 'native_cadence', 'persistence', 'previous_24h_repeat', 'preceding_25h_mean')



def verify_harms(decisions, actual):
    """Keep strict published >0 decisions after independent arithmetic checks."""
    expected, ties = [], []
    for group, lead, branch, control, independent, published in decisions:
        assert math.isfinite(independent) and math.isfinite(published)
        assert math.isclose(independent, published, rel_tol=1e-12, abs_tol=2e-10)
        if (independent > 0) != (published > 0):
            assert abs(independent) + abs(published) <= 2e-10
            ties.append({'group': group, 'lead': lead, 'branch': branch, 'control': control,
                         'independent_increase': independent, 'published_increase': published})
        if published > 0:
            expected.append((group, lead, branch, control, published))
    assert len(expected) == len(actual)
    for wanted, row in zip(expected, actual):
        assert tuple(row[k] for k in ('group', 'lead', 'branch', 'control')) == wanted[:4]
        assert row['mae_increase'] == wanted[4]
    return ties


def audit(capture, frozen):
    started = time.perf_counter()
    completed = json.loads((capture / 'complete.json').read_text())
    folder = capture / completed['attempt']
    for name, digest in completed['manifest'].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name
    receipt = json.loads((folder / 'receipt.json').read_text())
    origin, cutoff = receipt['origin'], receipt['cutoff']
    with np.load(frozen / 'prospective-results-s5/retrospective.npz') as archive:
        values = {k: archive[k] for k in (*NAMES, 'times', 'station_sites')}
    with np.load(frozen / 'baseline-primary-s6/baselines.npz') as archive:
        extra = {k: archive[k] for k in NAMES[3:]}
    with np.load(folder / 'support.npz') as archive:
        saved = {k: archive[k] for k in archive.files}
    times, sites = values['times'].tolist(), values['station_sites'].tolist()
    raw = json.loads((folder / 'raw.json').read_text())
    rows = {}
    for r in raw:
        assert r['stationId'] in sites and r['SENSOR_NUM'] == 100 and r['durCode'] == 'E'
        assert r['units'].strip().casefold() == 'us/cm'
        stamp = int((datetime.strptime(r['date'], '%Y-%m-%d %H:%M') + timedelta(hours=8)).replace(tzinfo=timezone.utc).timestamp())
        assert origin <= stamp <= cutoff <= receipt['received_at']
        rows.setdefault((r['stationId'], stamp), []).append(r)
    observed = {}
    for key, group in rows.items():
        if len({(str(r['value']), r.get('dataFlag'), r.get('obsDate')) for r in group}) != 1:
            continue
        r = group[0]
        try:
            value = float(r['value'])
        except (TypeError, ValueError):
            continue
        if key[1] in times and not str(r.get('dataFlag') or '').strip() and math.isfinite(value) and 0 <= value <= 60000:
            observed[key] = value
    checks = 0
    for i, stamp in enumerate(times):
        for j, site in enumerate(sites):
            value = observed.get((site, stamp))
            assert (value is None and math.isnan(saved['observed'][i, j])) or value == saved['observed'][i, j]
            checks += 1
    summary = {}
    decision_ties = {}
    for version in completed['summary']['versions']:
        predictions = {k: values[k] for k in NAMES}
        if version == 'supplemental_preorigin_primary_s6':
            predictions.update(extra)
        common = []
        for i, stamp in enumerate(times):
            for j, site in enumerate(sites):
                valid = (site, stamp) in observed and origin < stamp <= cutoff and all(math.isfinite(predictions[k][i, j]) and predictions[k][i, j] >= 0 for k in NAMES)
                assert valid == bool(saved[version][i, j])
                if valid:
                    common.append((i, j))
                checks += 1
        result = json.loads((folder / (version + '.json')).read_text())
        assert result['common_pairs'] == len(common)
        assert result['common_mask_sha256'] == hashlib.sha256(saved[version].astype('u1').tobytes()).hexdigest()
        decisions = []
        for panel in result['panels']:
            group, lead = panel['group'], panel['lead']
            def selected(i, j):
                site, delta = sites[j], times[i] - origin
                region = group == 'all' or (group == 'western' and site in ('PCT', 'CSE', 'EMM')) or (group == 'interior' and site not in ('PCT', 'CSE', 'EMM')) or group == 'station:' + site
                period = lead == 'all' or (lead == 'days1-3' and delta <= 3 * 86400) or (lead == 'days4-7' and 3 * 86400 < delta <= 7 * 86400) or (lead == 'days8-14' and 7 * 86400 < delta <= 14 * 86400)
                if lead.startswith('day:'):
                    day = int(lead.split(':')[1])
                    period = (day - 1) * 86400 < delta <= day * 86400
                return region and period
            pairs = [(i, j) for i, j in common if selected(i, j)]
            assert panel['pairs'] == len(pairs)
            checks += 1
            scores = {}
            for name in NAMES if pairs else ():
                errors = [float(predictions[name][i, j]) - observed[(sites[j], times[i])] for i, j in pairs]
                scores[name] = {'n': len(errors), 'mae': sum(abs(x) for x in errors) / len(errors),
                                'rmse': math.sqrt(sum(x*x for x in errors) / len(errors)), 'bias': sum(errors) / len(errors)}
                for metric, value in scores[name].items():
                    assert math.isclose(panel['scores'][name][metric], value, rel_tol=1e-12, abs_tol=1e-10)
                    checks += 1
                for control in (*NAMES[3:], 'free'):
                    if control != name:
                        other = [abs(float(predictions[control][i, j]) - observed[(sites[j], times[i])]) for i, j in pairs]
                        increase = scores[name]['mae'] - sum(other) / len(other)
                        published = panel['scores'][name]['mae'] - panel['scores'][control]['mae']
                        decisions.append((group, lead, name, control, increase, published))
            if not pairs:
                assert panel['scores'] == {} and panel['status'] == 'no_common_elapsed_support'
        decision_ties[version] = verify_harms(decisions, result['harms'])
        checks += len(result['harms'])
        summary[version] = {'pairs': len(common), 'harms': len(result['harms']), 'panels': len(result['panels'])}
    return {'passed': True, 'scalar_checks': checks, 'accepted_raw_observations': len(observed), 'versions': summary,
            'numerical_decision_ties': decision_ties, 'elapsed_seconds': time.perf_counter() - started, 'audit_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    parser.add_argument('frozen', type=Path)
    parser.add_argument('--receipt', type=Path, help='Optional NEW receipt; refuses overwrite. Default is read-only.')
    args = parser.parse_args()
    result = audit(args.capture, args.frozen)
    if args.receipt:
        with args.receipt.open('x') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result))
