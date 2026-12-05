"""Rebuild unchanged carrier fields from frozen source caches before any repair."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
import tomllib

import numpy as np
from scipy.spatial import cKDTree
import fdmr_py
from fdmr_plugins.fvcom import mesh as bm
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.roms import fields, grid, mesh as cm
from fdmr_runner import bay
from fdmr_runner.coast import Plane, bay_flows, join_parts

CORE = ('u', 'v', 'level')
START = int(dt.datetime(2026, 11, 21, tzinfo=dt.timezone.utc).timestamp())
END = int(dt.datetime(2026, 12, 5, tzinfo=dt.timezone.utc).timestamp())


def stamp(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y%m%dT%H%MZ')


def file_time(p):
    return int(dt.datetime.strptime(p.stem, '%Y%m%dT%H%MZ').replace(tzinfo=dt.timezone.utc).timestamp())


def published(path):
    out = {}
    for p in sorted(path.glob('*.fdf')):
        if p.name.count('.') != 1:
            continue
        _, _, n, _, steps, t0, step, fs = fdmr_py.read_field_file(str(p))
        for k, _, v in fs:
            if k not in CORE:
                continue
            a = np.asarray(v, np.float32).reshape(steps, n)
            for i in range(steps):
                t = t0 + i * step
                if START <= t <= END:
                    out.setdefault(t, {})[k] = a[i]
    return out


def parity(rebuilt, archived, ix=None):
    out = {k: {'max_abs': 0.0, 'squared_error': 0.0, 'pairs': 0, 'worst_time': None} for k in CORE}
    if set(rebuilt) != set(archived):
        raise ValueError('Parity does not have identical hourly support')
    for t in sorted(rebuilt):
        for k in CORE:
            v = rebuilt[t][k] if ix is None else rebuilt[t][k][ix]
            d = np.asarray(v, float) - np.asarray(archived[t][k], float)
            if not np.isfinite(d).all():
                raise ValueError('Nonfinite carrier comparison')
            err = float(np.max(np.abs(d)))
            if err > out[k]['max_abs']:
                out[k]['max_abs'], out[k]['worst_time'] = err, int(t)
            out[k]['squared_error'] += float(np.sum(d*d))
            out[k]['pairs'] += d.size
    for k, r in out.items():
        r['rmse'] = (r.pop('squared_error') / r['pairs'])**0.5
        r['gate_1e_4'] = r['max_abs'] <= 1e-4
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--prior', type=Path, required=True)
    p.add_argument('--additional', type=Path, required=True)
    p.add_argument('--region', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    probe, original = a.prior/'probe', a.prior/'input'
    cfg = tomllib.loads((a.region/'bay.toml').read_text())
    full = bm.Coarse.load(original/'bay/mesh.npz')
    bg = json.loads((probe/'geometry/bay.json').read_text())
    cg = json.loads((probe/'geometry/coast.json').read_text())
    delta = a.out/'delta-donor'
    (delta/'geometry').mkdir(parents=True)
    (delta/'reach.json').write_text('{"id":"delta"}')
    os.link(probe/'geometry/delta.json', delta/'geometry/delta.json')
    os.symlink(probe/'delta', delta/'delta', target_is_directory=True)
    edges = bm.classify(full, cfg['mesh']['open_sea'], cfg['mesh'].get('handoffs', []))
    edges = bay.add_cut_edges(full, edges, bay.join_of(delta, full, 'bay', edges), cfg.get('join', {}).get('cut_edges_m', 400.0))
    source = {file_time(f): f for f in (a.additional/'bay/hours').glob('*.npz')}
    source.update({file_time(f): f for f in (a.additional/'bay/forecast').glob('*.npz')})
    times = list(range(START, END+1, 3600))
    if any(t not in source for t in times):
        raise ValueError('Missing full Bay source knot')
    raw = {t: {k: np.load(source[t])[k] for k in CORE} for t in times}
    corrected, correction = bay.correct_outflow(full, edges, raw, delta, 'bay')
    dist, ix = cKDTree(np.c_[full.x, full.y]).query(np.c_[bg['x'], bg['y']])
    if dist.max() > 1:
        raise ValueError('Bay geometry identity failed')
    bp = published(probe/'bay')
    bay_parity = parity(corrected, bp, ix)
    cache = a.out/'bay-full-corrected'
    cache.mkdir()
    for t, h in corrected.items():
        np.savez_compressed(cache/(stamp(t)+'.npz'), **h)
    np.savez_compressed(a.out/'bay-full-edges.npz', **{k: np.asarray(v, int).reshape(-1, 2) for k, v in edges.items()})
    donor = {**bg, 'join': bg['edges']['coast'], 'id': 'bay'}
    cgraw = grid.Grid.load(original/'coast/grid.npz')
    m = cm.build(cgraw, donor)
    m.depth = np.minimum(m.depth, 100)
    if len(m.x) != len(cg['x']) or np.max(np.hypot(m.x-cg['x'], m.y-cg['y'])) > 1 or not np.array_equal(m.tri, cg['triangles']):
        raise ValueError('Unchanged coastal geometry identity failed')
    boxes = {file_time(f): f for f in (original/'coast/boxes').glob('*.npz') if file_time(f) >= START}
    boxes.update({file_time(f): f for f in (a.additional/'coast/forecast').glob('*.npz')})
    ts = np.array(sorted(boxes))
    if not np.all(np.diff(ts) == 3*3600):
        raise ValueError('Missing original three-hour coast source knot')
    at = {int(t): fields.on_mesh(m, {k: np.load(boxes[t])[k] for k in CORE}) for t in ts}
    rawc = fields.between(ts, at, np.array(times))
    seg, cxy = join_parts(m, 15000)
    td, q = bay_flows(donor, m, seg, bp)
    mc = match_crossings(Plane(m.x, m.y, m.tri, m.depth), m.join.tolist(), m.open.tolist(), cxy, rawc, np.array(times), td, q, seg)
    cp = published(probe/'coast')
    coast_parity = parity(mc['data'], cp)
    coast_cache = a.out/'coast-rebuilt'
    coast_cache.mkdir()
    for t, h in mc['data'].items():
        np.savez_compressed(coast_cache/(stamp(t)+'.npz'), **h)
    result = {'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'knots': len(times), 'start': START, 'end': END, 'bay_node_mapping_max_m': float(dist.max()),
              'bay_parity': bay_parity, 'coast_parity': coast_parity, 'bay_correction': correction,
              'coast_max_flow_miss_m3s': float(np.max(np.abs(mc['after']-mc['target']))),
              'coast_raw_source_range': [int(ts[0]), int(ts[-1])],
              'source_files': {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in [*[source[t] for t in times], *boxes.values()]},
              'scope': 'Core u/v/level reconstruction only; scalar station assimilation is not reconstructed or claimed. Fixed historical caches, no as-issued forecast validation.'}
    result['all_core_parity_pass'] = all(row['gate_1e_4'] for part in [bay_parity, coast_parity] for row in part.values())
    (a.out/'parity.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k: result[k] for k in ['all_core_parity_pass', 'bay_parity', 'coast_parity']}), flush=True)
    if not result['all_core_parity_pass']:
        sys.exit(2)


if __name__ == '__main__':
    main()
