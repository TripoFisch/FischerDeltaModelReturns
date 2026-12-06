"""Bounded, immutable observation vintages for the already frozen s5 forecast."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np

BRANCHES = ('free', 'once_initialized', 'native_cadence')
BASELINES = ('persistence', 'previous_24h_repeat', 'preceding_25h_mean')
MAX_BYTES = 7_000_000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    """An existing scientific receipt is never overwritten."""
    payload = (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()
    if len(payload) >= 8_000_000:
        raise ValueError('public artifact exceeds size bound')
    with Path(path).open('xb') as stream:
        stream.write(payload)


def utc(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def endpoint(origin, cutoff, now):
    if cutoff > now or cutoff <= origin:
        raise ValueError('unelapsed or empty observation request')
    def stamp(t):
        return datetime.fromtimestamp(t - 28800, timezone.utc).strftime('%Y-%m-%d %H:%M')
    return 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?' + urlencode({
        'Stations': 'OBI,MDM,PPT,PCT,CSE,EMM,ANH,JER', 'SensorNums': '100',
        'dur_code': 'E', 'Start': stamp(origin), 'End': stamp(cutoff)})


def fetch(url):
    started = int(time.time())
    with urlopen(Request(url, headers={'User-Agent': 'FDMR-salinity-verification/1'}), timeout=45) as response:
        body = response.read(MAX_BYTES + 1)
        status = response.status
        headers = {k: response.headers.get(k) for k in ('Date', 'Last-Modified', 'ETag', 'Content-Type')}
    if len(body) > MAX_BYTES or status != 200:
        raise ValueError('response status or byte bound failed')
    return body, {'request_started': started, 'received_at': int(time.time()),
                  'http_status': status, 'headers': headers, 'url': url}


def normalize(raw, sites, origin, cutoff, received, targets):
    """Retain every raw row and an explicit decision; reject ambiguous duplicates."""
    if cutoff > received:
        raise ValueError('unelapsed verification cutoff')
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError('provider response is not a list')
    ti = {int(t): i for i, t in enumerate(targets)}
    si = {s: j for j, s in enumerate(sites)}
    normalized = []
    for row in rows:
        site = row.get('stationId')
        if site not in si or row.get('SENSOR_NUM') != 100 or row.get('durCode') != 'E' or str(row.get('units', '')).strip().upper() != 'US/CM':
            raise ValueError('unexpected station, sensor, duration or units')
        stamp = int(datetime.strptime(row['date'].strip(), '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp()) + 28800
        # An endpoint that unexpectedly broadens the requested time window is a hard failure.
        if stamp < origin or stamp > cutoff or stamp > received:
            raise ValueError('provider returned outside elapsed requested interval')
        try:
            value = float(row['value'])
        except (ValueError, TypeError):
            value = None
        if value is not None and not math.isfinite(value):
            value = None
        reason = ('not_exact_target' if stamp not in ti else
                  'flagged' if str(row.get('dataFlag') or '').strip() else
                  'missing_or_out_of_range' if value is None or not 0 <= value <= 60000 else 'accepted')
        normalized.append({'site': site, 't': stamp, 'value': value, 'flag': row.get('dataFlag'),
                           'obsDate': row.get('obsDate'), 'received_at': received, 'decision': reason})
    grouped = {}
    for row in normalized:
        grouped.setdefault((row['site'], row['t']), []).append(row)
    observed = np.full((len(targets), len(sites)), np.nan)
    for (site, stamp), group in grouped.items():
        signatures = {(r['value'], r['flag'], r['obsDate']) for r in group}
        if len(signatures) > 1:
            for row in group:
                row['decision'] = 'conflicting_duplicate'
        elif group[0]['decision'] == 'accepted':
            observed[ti[stamp], si[site]] = group[0]['value']
    qa = {s: dict(Counter(r['decision'] for r in normalized if r['site'] == s)) for s in sites}
    return observed, normalized, qa


def revisions(previous, current):
    def mapping(rows):
        result = {}
        for row in rows:
            key = (row['site'], row['t'])
            signature = {k: row[k] for k in ('value', 'flag', 'obsDate', 'decision')}
            if signature not in result.setdefault(key, []):
                result[key].append(signature)
        return result
    old, new = mapping(previous), mapping(current)
    return [{'site': k[0], 't': k[1], 'kind': 'added' if k not in old else 'withdrawn' if k not in new else 'changed',
             'previous': old.get(k), 'current': new.get(k)}
            for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)]


def load_frozen(root, methods_path, plan):
    paths = {'prediction_sha256': root / 'prospective-results-s5/retrospective.npz',
             'forecast_receipt_sha256': root / 'prospective-results-s5/prospective-receipt.json',
             'baseline_sha256': root / 'baseline-primary-s6/baselines.npz',
             'baseline_receipt_sha256': root / 'baseline-primary-s6/receipt.json',
             'methods_sha256': methods_path}
    for key, path in paths.items():
        if sha(path) != plan[key]:
            raise ValueError('frozen input hash changed: ' + key)
    receipt, baseline = read(paths['forecast_receipt_sha256']), read(paths['baseline_receipt_sha256'])
    if receipt['origin'] != plan['origin'] or receipt['end'] != plan['forecast_end'] or receipt['predictions_frozen_at'] >= plan['origin']:
        raise ValueError('forecast origin/availability contract failed')
    if not baseline['eligible'] or baseline['capture_completed'] >= plan['origin'] or baseline['prediction_sha256'] != plan['prediction_sha256']:
        raise ValueError('supplemental baseline availability failed')
    with np.load(paths['prediction_sha256'], allow_pickle=False) as archive:
        data = {k: archive[k] for k in ('times', 'station_sites', *BRANCHES, *BASELINES)}
    with np.load(paths['baseline_sha256'], allow_pickle=False) as archive:
        supplement = {k: archive[k] for k in ('times', 'sites', *BASELINES)}
    if data['station_sites'].tolist() != plan['sites'] or supplement['sites'].tolist() != plan['sites'] or not np.array_equal(data['times'], supplement['times']):
        raise ValueError('frozen station/time supports differ')
    spec = importlib.util.spec_from_file_location('frozen_salinity_methods', methods_path)
    methods = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(methods)
    return data, supplement, methods, paths


@contextmanager
def locked(root):
    """Kernel lock releases after a crash; no stale PID or automatic lock deletion."""
    root.mkdir(parents=True, exist_ok=True)
    with (root / '.capture.lock').open('a+b') as stream:
        if os.name == 'nt':
            import msvcrt
            stream.write(b'0')
            stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            if os.name == 'nt':
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def verify_manifest(folder, manifest):
    for name, expected in manifest.items():
        path = folder / name
        if path.parent != folder or sha(path) != expected:
            raise ValueError('retained capture artifact changed: ' + name)


def enforce_root_identity(root, identity):
    """Pin one scientific/code version for the whole root, including failed attempts."""
    registry = root / 'identity.json'
    records = [*root.glob('*/complete.json'), *root.glob('*/attempt-*/request.json')]
    if registry.exists() and read(registry) != identity:
        raise ValueError('output root identity changed; use a new version root')
    for path in records:
        if read(path).get('identity') != identity:
            raise ValueError('completed or interrupted capture has another identity; use a new version root')
    if not registry.exists():
        write(registry, identity)


def run(root, frozen_root, methods_path, plan_path, *, now=None, cutoff=None, fetcher=fetch):
    now = int(time.time()) if now is None else int(now)
    plan = read(plan_path)
    data, supplement, methods, frozen_paths = load_frozen(frozen_root, methods_path, plan)
    if cutoff is not None and (cutoff > now or cutoff > plan['forecast_end']):
        raise ValueError('unelapsed or unsupported target cutoff')
    cutoff = min(now // 900 * 900, plan['forecast_end']) if cutoff is None else cutoff
    if now >= plan['stop_after']:
        return {'status': 'expired', 'stop_after': plan['stop_after'], 'network_requests': 0}
    if cutoff <= plan['origin']:
        return {'status': 'pending_first_target', 'network_requests': 0}
    url = endpoint(plan['origin'], cutoff, now)
    identity = {'plan_sha256': sha(plan_path), 'code_sha256': sha(Path(__file__)),
                'methods_sha256': plan['methods_sha256'], 'qa_version': plan['qa_version']}
    bucket = datetime.fromtimestamp(now, timezone.utc).strftime('%Y%m%dT%H')
    with locked(root):
        # This precedes creation of a new attempt or any network request, across hours.
        enforce_root_identity(root, identity)
        folder = root / bucket
        folder.mkdir(exist_ok=True)
        complete = folder / 'complete.json'
        if complete.exists():
            completed = read(complete)
            if completed['identity'] != identity:
                raise ValueError('same-hour capture has another code/QA version; use a new version root')
            verify_manifest(folder / completed['attempt'], completed['manifest'])
            return {**completed['summary'], 'status': 'already_complete', 'network_requests': 0}
        attempts = sorted(folder.glob('attempt-*'))
        if len(attempts) >= 3:
            raise ValueError('three-attempt hourly bound reached; retained failures need review')
        attempt = folder / f'attempt-{len(attempts) + 1:03d}'
        attempt.mkdir()
        write(attempt / 'request.json', {'identity': identity, 'requested_at': now, 'cutoff': cutoff, 'url': url})
        try:
            raw, receipt = fetcher(url)
            if receipt['request_started'] < now or receipt['received_at'] < receipt['request_started']:
                raise ValueError('invalid actual receipt clock')
            (attempt / 'raw.json').write_bytes(raw)
            receipt.update(raw_sha256=sha(attempt / 'raw.json'), bytes=len(raw), cutoff=cutoff, origin=plan['origin'])
            write(attempt / 'receipt.json', receipt)
            observed, normalized, qa = normalize(raw, plan['sites'], plan['origin'], cutoff, receipt['received_at'], data['times'])
            write(attempt / 'normalized.json', normalized)
            previous = []
            previous_capture = None
            for prior in sorted(root.glob('*/complete.json'), reverse=True):
                if prior.parent.name < bucket:
                    prior_receipt = read(prior)
                    prior_folder = prior.parent / prior_receipt['attempt']
                    verify_manifest(prior_folder, prior_receipt['manifest'])
                    previous = read(prior_folder / 'normalized.json')
                    previous_capture = prior.parent.name
                    break
            changes = revisions(previous, normalized)
            write(attempt / 'revisions.json', {'previous_capture': previous_capture, 'changes': changes})
            summary = {'capture': bucket, 'cutoff': cutoff, 'cutoff_utc': utc(cutoff), 'received_at': receipt['received_at'],
                       'prediction_sha256': plan['prediction_sha256'], 'qa_version': plan['qa_version'],
                       'elapsed_target_times': int(np.count_nonzero(data['times'] <= cutoff)),
                       'pending_target_times': int(np.count_nonzero(data['times'] > cutoff)),
                       'accepted_observations': int(np.isfinite(observed).sum()), 'versions': {}}
            masks = {}
            for version in plan['baseline_versions']:
                predictions = {k: data[k] for k in (*BRANCHES, *BASELINES)}
                if version == 'supplemental_preorigin_primary_s6':
                    predictions.update({k: supplement[k] for k in BASELINES})
                result, mask = methods.score(data['times'], observed, predictions, plan['sites'], plan['origin'], cutoff)
                masks[version] = mask
                supports = {site: {'n': int(mask[:, j].sum()),
                                  'first': int(data['times'][mask[:, j]][0]) if mask[:, j].any() else None,
                                  'last': int(data['times'][mask[:, j]][-1]) if mask[:, j].any() else None}
                            for j, site in enumerate(plan['sites'])}
                result.update(baseline_version=version, qa_version=plan['qa_version'], qa=qa, station_support=supports,
                              cutoff=cutoff, received_at=receipt['received_at'], prediction_sha256=plan['prediction_sha256'],
                              raw_sha256=receipt['raw_sha256'], storm_panel='unclassified; no outcome-selected subset',
                              missing_horizon_hours=19, observation_vintage=bucket, units='uS/cm')
                write(attempt / (version + '.json'), result)
                summary['versions'][version] = {'common_pairs': result['common_pairs'], 'station_support': supports,
                    'all': result['panels'][0]['scores'], 'harms': len(result['harms']), 'daily_means': len(result['daily_means'])}
            np.savez_compressed(attempt / 'support.npz', times=data['times'], sites=np.array(plan['sites']), observed=observed, **masks)
            # Verify prediction and receipt bytes again after all arithmetic.
            for key, path in frozen_paths.items():
                if sha(path) != plan[key]:
                    raise ValueError('frozen inputs changed during scoring')
            write(attempt / 'summary.json', summary)
            manifest = {p.name: sha(p) for p in sorted(attempt.iterdir()) if p.is_file()}
            write(complete, {'identity': identity, 'attempt': attempt.name, 'manifest': manifest, 'summary': summary})
            return {**summary, 'status': 'completed', 'network_requests': 1}
        except Exception as exc:
            write(attempt / 'failure.json', {'failed_at': int(time.time()), 'type': type(exc).__name__, 'message': str(exc)})
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--frozen-root', type=Path, required=True)
    parser.add_argument('--methods', type=Path, required=True)
    parser.add_argument('--plan', type=Path, default=Path(__file__).with_name('plan.json'))
    parser.add_argument('--cutoff', type=int)
    args = parser.parse_args()
    print(json.dumps(run(args.out, args.frozen_root, args.methods, args.plan, cutoff=args.cutoff), allow_nan=False))


if __name__ == '__main__':
    main()
