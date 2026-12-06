"""Reproduce passive eligibility/gradient diagnostics from retained source bytes."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from datetime import datetime
import hashlib
import io
import csv
import json
import math
from pathlib import Path
import statistics
import tarfile
import tomllib

from fdmr_adapters import swot
from fdmr_adapters.units import iso_utc
from fdmr_geo import along, nearest_on_line, shortest_path
from fdmr_geo.elevation import Level, VerticalReference, difference, surface_slope

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_sources():
    with tarfile.open(HERE / 'source-evidence.tar.gz') as tf:
        manifest = json.load(tf.extractfile('observations/manifest.json'))
        out = {}
        for row in manifest:
            if 'path' not in row:
                continue
            raw = tf.extractfile('observations/' + row['path']).read()
            assert hashlib.sha256(raw).hexdigest() == row['sha256']
            if 'error' not in row:
                out[row['name']] = (json.loads(raw), row['sha256'])
    return out, manifest


def stations(sources, start, end):
    found, counts = {}, {}
    for name, (raw, digest) in sources.items():
        records = []
        if name.startswith('noaa-'):
            site = name[5:]
            for row in raw.get('data', []):
                t = iso_utc(row['t'])  # request explicitly GMT
                quality = ('good' if row.get('q') == 'v' else 'suspect' if row.get('q') == 'p' else 'unknown')
                if row.get('f') != '0,0,0,0':
                    quality = 'unknown'
                try:
                    value = float(row['v'])
                except (ValueError, KeyError):
                    continue
                records.append(Level(value, 'm', VerticalReference('NAVD88', 'national'), t, t,
                                     site, quality, digest))
        elif name.startswith('rws-'):
            site = name[4:]
            for w in raw.get('WaarnemingenLijst', []):
                meta = w['AquoMetadata']
                assert meta['Grootheid']['Code'] == 'WATHTE' and meta['Eenheid']['Code'] == 'cm'
                assert meta['Hoedanigheid']['Code'] == 'NAP' and meta['WaardeBewerkingsMethode']['Code'] == 'NVT'
                for row in w['MetingenLijst']:
                    t = iso_utc(row['Tijdstip'])
                    q = row['WaarnemingMetadata']
                    code = q.get('Kwaliteitswaardecode', '')
                    status = q.get('Statuswaarde', '')
                    # Do not claim unchecked readings have been independently verified.
                    quality = ('suspect' if code in ('00', '25') and status == 'Ongecontroleerd' else 'unknown')
                    v = (row.get('Meetwaarde') or {}).get('Waarde_Numeriek')
                    if v is not None:
                        records.append(Level(float(v) * .01, 'm', VerticalReference('NAP', 'national'),
                                             t, t, site, quality, digest))
        else:
            continue
        records = [r for r in records if start <= r.start_utc < end]
        assert len({r.start_utc for r in records}) == len(records), f'duplicate station time {name}'
        found[site] = {r.start_utc: r for r in records}
        counts[site] = {'rows': len(records), 'quality': dict(Counter(r.quality for r in records)),
                        'source_sha256': digest, 'total_height_uncertainty_m': None,
                        'time_support': 'native timestamp; sub-sample averaging not harmonized'}
    return found, counts


def position(geometry, lonlat):
    best = None
    for i, line in enumerate(geometry['lines']):
        _, _, off, at = nearest_on_line(line, lonlat)
        if best is None or off < best['offset_m']:
            best = {'element': i, 'offset_m': off, 'at_m': at, 'line_length_m': along(line)[-1]}
    return best


def path_between(geometry, a, b):
    pa, pb = position(geometry, a), position(geometry, b)
    if max(pa['offset_m'], pb['offset_m']) > 5000:
        return None, {'reason': 'station more than 5 km from mapped path', 'up': pa, 'down': pb}
    if not geometry.get('network'):
        if ((pa['element'] == 0 and pa['at_m'] == 0 and pa['offset_m'] > 0)
                or (pb['element'] == len(geometry['elements']) - 1
                    and pb['at_m'] == pb['line_length_m'] and pb['offset_m'] > 0)):
            return None, {'reason': 'station projects onto outer endpoint; along-water support incomplete', 'up': pa, 'down': pb}
        for p in (pa, pb):
            el = geometry['elements'][p['element']]
            p['chainage_m'] = el['start_m'] + p['at_m'] / p['line_length_m'] * (el['end_m'] - el['start_m'])
        length = pb['chainage_m'] - pa['chainage_m']
    else:
        adj = {}
        def edge(u, v, length):
            adj.setdefault(u, []).append((v, length, length))
            adj.setdefault(v, []).append((u, length, length))
        for i, (el, line) in enumerate(zip(geometry['elements'], geometry['lines'])):
            parts = [(0., str(el['up'])), (along(line)[-1], str(el['down']))]
            if pa['element'] == i:
                parts.append((pa['at_m'], 'endpoint-a'))
            if pb['element'] == i:
                parts.append((pb['at_m'], 'endpoint-b'))
            parts.sort()
            for (s, u), (t, v) in zip(parts, parts[1:]):
                edge(u, v, t - s)
        path = shortest_path(adj, 'endpoint-a', 'endpoint-b')
        length = sum(row[1] for row in path[1:]) if path else None
    return length, {'up': pa, 'down': pb, 'path': 'published mapped centreline, not a new survey',
                    'distance_uncertainty_included': False}


def compare_pair(values, up, down, length, path_info, evidence):
    common = sorted(set(values.get(up, {})) & set(values.get(down, {})))
    level_differences = []
    for t in common:
        d = difference(values[up][t], values[down][t], same_support=False, allow_suspect=True)
        if d['eligible']:
            level_differences.append(d['difference_m'])
    views = {}
    for suspect in (False, True):
        rows = []
        rejected = Counter()
        for t in common:
            result = surface_slope(values[up][t], values[down][t], length or float('nan'),
                                   path_evidence=evidence, allow_suspect=suspect)
            if result['eligible']:
                rows.append([t, result['difference_m'], result['slope']])
            else:
                rejected.update(result['reasons'])
        slopes = [r[2] for r in rows]
        views['including_suspect' if suspect else 'good_only'] = {
            'pairs': len(rows), 'excluded': dict(rejected), 'rows_utc_difference_m_slope': rows,
            'mean_slope': statistics.mean(slopes) if slopes else None,
            'min_slope': min(slopes) if slopes else None, 'max_slope': max(slopes) if slopes else None,
            'reverse_gradient_samples': sum(s < 0 for s in slopes), 'total_uncertainty': None}
    return {'upstream': up, 'downstream': down, 'exact_timestamp_pairs': len(common),
            'including_suspect_mean_level_difference_m': statistics.mean(level_differences) if level_differences else None,
            'including_suspect_reverse_level_difference_samples': sum(d < 0 for d in level_differences),
            'distance_m': length, 'path': path_info, 'views': views,
            'interpretation': 'Nominal-datum surface-gradient diagnostic; native sampling, unresolved averaging and error covariance; not velocity or friction slope.'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    ap.add_argument('--check', action='store_true', help='Verify retained result without rewriting it')
    args = ap.parse_args()
    plan = json.loads((HERE / 'plan.json').read_bytes())
    snapshot = json.loads((HERE / 'snapshot.json').read_bytes())
    assert snapshot['plan_sha256'] == sha(HERE / 'plan.json')
    start, end = [int(datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()) for t in plan['window_utc']]
    sources, manifest = load_sources()
    values, inventory = stations(sources, start, end)
    pairs = {}
    meuse_cfg = tomllib.loads((ROOT / 'regions/rhine-meuse/region.toml').read_text(encoding='utf-8'))
    specs = next(r['channel_measure']['gauges'] for r in meuse_cfg['reaches'] if r['id'] == 'maas')
    geo = snapshot['published']['rhine-meuse']['geometry']['maas']
    pairs['rhine-meuse'] = []
    for spec in specs:
        a, b = spec['levels']
        length, path_info = path_between(geo['data'], (a['lon'], a['lat']), (b['lon'], b['lat']))
        pairs['rhine-meuse'].append(compare_pair(values, a['site'], b['site'], length, path_info, geo['sha256']))
    col_cfg = tomllib.loads((ROOT / 'regions/columbia/tidal.toml').read_text(encoding='utf-8'))
    col_st = {s['site']: s for s in col_cfg['stations']}
    geo = snapshot['published']['columbia']['geometry']['tidal']
    pairs['columbia'] = []
    order = ['9439201', '9440357', '9440569', '9439040']
    for up, down in zip(order, order[1:]):
        a, b = col_st[up], col_st[down]
        length, path_info = path_between(geo['data'], (a['lon'], a['lat']), (b['lon'], b['lat']))
        pairs['columbia'].append(compare_pair(values, up, down, length, path_info, geo['sha256']))
    satellite = []
    for name, (raw, digest) in sources.items():
        if not name.startswith('swot-'):
            continue
        parsed = swot.parse(raw['results']['csv'], collection=swot.COLLECTION)
        raw_rows = list(csv.DictReader(io.StringIO(raw['results']['csv'])))
        satellite.append({'site': name[5:], 'source_sha256': digest, 'raw_passes': len(raw_rows),
                          'raw_quality': dict(Counter(r['reach_q'] for r in raw_rows)),
                          'retained': {f: [asdict(v) for v in vs] for f, vs in parsed.items()},
                          'absolute_model_comparison': 'unavailable: no pass-time model WSE on verified common datum',
                          'width_comparison': 'existing representative width remains a different operator; no pass-time skill claimed'})
    result = {'plan_sha256': sha(HERE / 'plan.json'), 'snapshot_sha256': sha(HERE / 'snapshot.json'),
              'source_archive_sha256': sha(HERE / 'source-evidence.tar.gz'), 'requests': manifest,
              'window_utc': plan['window_utc'], 'inventory': inventory, 'paired_gradients': pairs,
              'satellite': satellite, 'sacramento_absolute_gauge_check': {
                  'eligible_pairs': 0, 'reason': 'Current gauge-zero metadata does not establish a dated historical datum tie or complete common vertical reference.',
                  'retained_gauge_height_rows': {s['site']: len(s['rows']) for s in snapshot['series'] if s['parameter'] == 'gage_height'},
                  'historical_tie_and_total_error': 'unavailable'},
              'prediction_change': 'none; passive checks and source-metadata repair only',
              'model_defaults_changed': False}
    if args.check:
        def equal(a, b, where='result'):
            if isinstance(a, dict):
                assert isinstance(b, dict) and a.keys() == b.keys(), where
                for key in a:
                    equal(a[key], b[key], where + '.' + key)
            elif isinstance(a, list):
                assert isinstance(b, list) and len(a) == len(b), where
                for i, (x, y) in enumerate(zip(a, b)):
                    equal(x, y, f'{where}[{i}]')
            elif isinstance(a, float):
                assert isinstance(b, (float, int)) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-12), where
            else:
                assert a == b, where
        equal(result, json.loads(args.output.read_bytes()))
        print('elevation result reproduced; all source hashes and exclusions verified')
        return
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({'output': str(args.output), 'bytes': args.output.stat().st_size,
                      'inventory': inventory, 'pair_counts': {k: [r['exact_timestamp_pairs'] for r in v] for k, v in pairs.items()}}))


if __name__ == '__main__':
    main()
