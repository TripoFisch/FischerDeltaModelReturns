"""Execute the frozen February multi-hour diagnostic; no fitted corrections."""
import gzip
import hashlib
import json
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'gate_adcp_benchmark'))
from acquire import ARCHIVE_SHA, PLAN_SHA, save, sha
from native_operator import BRANCHES, STATUS, NativeFields, offset_point
from parse_usgs import Reader, ensembles

FIXED_PST = {'status': 'verified', 'offset_seconds': -28800}
OFFSETS = ((25, 0), (-25, 0), (0, 25), (0, -25))


def run(root):
    source = root / 'source'
    out = root / 'evidence'
    assert sha(source / 'plan.json') == PLAN_SHA
    assert sha(root / 'originals' / '2017_February.zip') == ARCHIVE_SHA
    receipts = json.loads((out / 'source-receipts.json').read_text())
    assert len(receipts['fields']) == 20
    fields = NativeFields(root, receipts['fields'])
    profiles, witnesses, transects = [], [], []
    totals = Counter()
    old_cohort = []
    with zipfile.ZipFile(root / 'originals' / '2017_February.zip') as archive:
        names = [n for n in archive.namelist() if n.upper().endswith('.TXT') and '/__MACOSX/' not in n]
        starts = {}
        for name in names:
            with archive.open(name) as raw:
                starts[name] = next(ensembles(Reader(raw, name), FIXED_PST))['clock_utc']
        names.sort(key=starts.__getitem__)
        assert len(names) == 32
        for tid, name in enumerate(names):
            counts = Counter()
            block = {k: [] for k in ('profile', 'depth', 'interval', 'obs', 'percent_good', 'predictions', 'status', 'derivative5s')}
            first_profile = len(profiles)
            previous_time = None
            with archive.open(name) as raw:
                for e in ensembles(Reader(raw, name), FIXED_PST):
                    pid = len(profiles)
                    timestamp = datetime.fromisoformat(e['clock_utc']).timestamp()
                    if previous_time is not None:
                        counts['nonincreasing_clocks'] += timestamp <= previous_time
                    previous_time = timestamp
                    counts['ensembles'] += 1
                    counts['exported_bins'] += len(e['bins'])
                    assert e['ensembles_averaged'] == 5
                    profiles.append({'id': pid, 'transect': tid, 'member': name, 'ensemble': e['number'], 'section': e['section'],
                                     'clock_raw': e['clock_raw'], 'clock_utc': e['clock_utc'], 'timestamp': timestamp,
                                     'elapsed_seconds': e['elapsed_seconds'], 'ensembles_averaged': e['ensembles_averaged'],
                                     'point': [e['longitude'], e['latitude']], 'navigation_valid': e['navigation_valid'],
                                     'measured_middle_bounds_m': e['measured_middle_bounds_m'], 'exported_bins': len(e['bins'])})
                    if not e['navigation_valid']:
                        counts['invalid_navigation_ensembles'] += 1
                        continue
                    lower, upper = e['measured_middle_bounds_m']
                    eligible = []
                    for b in e['bins']:
                        if b['east_m_s'] is None or b['north_m_s'] is None:
                            counts['missing_observed_vector_bins'] += 1
                        elif not lower <= b['depth_m'] <= upper:
                            counts['outside_measured_middle_bins'] += 1
                        else:
                            eligible.append(b)
                    if not eligible:
                        continue
                    n = len(eligible)
                    counts['finite_measured_bins'] += n
                    intervals = np.array([b['cell_interval_m'] for b in eligible])
                    point = np.array([e['longitude'], e['latitude']])
                    keep_witness = pid % 100 == 0 or pid == first_profile
                    prediction = np.full((n, len(BRANCHES), 2), np.nan)
                    statuses = np.full((n, len(BRANCHES)), 255, np.uint8)
                    wrow = {'profile': pid, 'branches': {}}
                    value, uniform, slope, status, witness = fields.predict(timestamp, point, intervals, keep_witness)
                    prediction[:, 0], prediction[:, 1] = value, uniform
                    statuses[:, 0] = status
                    statuses[:, 1] = np.where(np.all(np.isfinite(uniform), axis=1), 0, np.where(status != 0, status, 5))
                    if keep_witness:
                        wrow['branches']['native'] = witness
                    locations = [(timestamp - 1800, point), (timestamp + 1800, point)]
                    locations += [(timestamp, offset_point(point, east, north)) for east, north in OFFSETS]
                    for branch, (t, p) in enumerate(locations, 2):
                        value, _, _, status, witness = fields.predict(t, p, intervals, keep_witness)
                        prediction[:, branch], statuses[:, branch] = value, status
                        if keep_witness:
                            wrow['branches'][BRANCHES[branch]] = witness
                    for branch, label in enumerate(BRANCHES):
                        for code, count in zip(*np.unique(statuses[:, branch], return_counts=True)):
                            counts[f'{label}:{STATUS[int(code)]}'] += int(count)
                    if keep_witness:
                        witnesses.append(wrow)
                    block['profile'].extend([pid] * n)
                    block['depth'].extend(b['depth_m'] for b in eligible)
                    block['interval'].extend(intervals)
                    block['obs'].extend((b['east_m_s'], b['north_m_s']) for b in eligible)
                    block['percent_good'].extend(b['percent_good'] for b in eligible)
                    block['predictions'].extend(prediction)
                    block['status'].extend(statuses)
                    block['derivative5s'].extend(slope)
                    if tid == 0 and abs(timestamp - datetime.fromisoformat('2017-02-27T18:00:00+00:00').timestamp()) <= 300:
                        location = fields.locate(point)
                        frozen, _, _, _ = fields.at_hour(datetime.fromisoformat('2017-02-27T18:00:00+00:00').timestamp(), location, intervals)
                        for i, b in enumerate(eligible):
                            if np.all(np.isfinite(frozen[i])):
                                old_cohort.append({'ensemble': e['number'], 'depth_m': b['depth_m'], 'obs': block['obs'][-n + i],
                                                   'snapshot': frozen[i].tolist(),
                                                   'bracketed': prediction[i, 0].tolist() if np.all(np.isfinite(prediction[i, 0])) else None,
                                                   'uniform': prediction[i, 1].tolist() if np.all(np.isfinite(prediction[i, 1])) else None})
            arrays = {k: np.asarray(v) for k, v in block.items()}
            arrays['profile'] = arrays['profile'].astype(np.int32)
            arrays['percent_good'] = arrays['percent_good'].astype(np.int16)
            arrays['status'] = arrays['status'].astype(np.uint8)
            filename = f'pairs-{tid:02d}.npz'
            np.savez_compressed(out / filename, **arrays)
            if (out / filename).stat().st_size >= 8_000_000:
                raise ValueError('Public block exceeds frozen size limit')
            row = {'transect': tid, 'member': name, 'first_clock_utc': starts[name], 'first_profile': first_profile,
                   'last_profile': len(profiles) - 1, 'pair_file': filename, 'counts': dict(counts)}
            transects.append(row)
            totals.update(counts)
            print(json.dumps(row), flush=True)
    with gzip.open(out / 'profiles.json.gz', 'wt') as stream:
        json.dump(profiles, stream, allow_nan=False)
    with gzip.open(out / 'operator-witnesses.json.gz', 'wt') as stream:
        json.dump(witnesses, stream, allow_nan=False)
    # Preserve the entire preceding cohort, including any new bracket-depth failures.
    save(out / 'snapshot-overlap.json', old_cohort)
    save(out / 'native-attributes.json', fields.attributes)
    save(out / 'inventory.json', {'plan_sha256': PLAN_SHA, 'branches': BRANCHES, 'status_codes': STATUS,
                                 'counts': dict(totals), 'transects': transects, 'profile_count': len(profiles),
                                 'witness_profiles': len(witnesses), 'source_geometry_sha256': fields.geometry_digest})
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in source.glob('*.py')}
    save(out / 'execution-source-hashes.json', hashes)
    print('Completed original extraction and all frozen operator branches.', flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
