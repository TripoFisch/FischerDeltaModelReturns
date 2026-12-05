"""Build three controlled core-field publications for matched dye replays.

No station scalar correction, layer reconstruction, or forecast issue is claimed.
Existing node diffusivities and Bay storage/mouth flags are retained exactly.
"""
from __future__ import annotations
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil

import numpy as np
from scipy.spatial import cKDTree
import fdmr_py
from fdmr_plugins import meshjoin
from fdmr_plugins.fvcom import mesh as bm
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.roms import fields, grid, mesh as cm
from fdmr_runner.coast import Plane, bay_flows, join_parts
from reconstruct import CORE, START, END, file_time, parity, published, stamp


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_core(path, reach, hours):
    path.mkdir(parents=True, exist_ok=True)
    receipt = []
    for day in sorted({dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d') for t in hours}):
        ts = sorted(t for t in hours if dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d') == day)
        if len(ts) > 1 and not np.all(np.diff(ts) == 3600):
            raise ValueError('Cannot bridge missing source hours')
        n = len(hours[ts[0]]['u'])
        data = [(k, 'm' if k == 'level' else 'm/s', False, np.stack([hours[t][k] for t in ts]).astype(np.float32).ravel().tolist()) for k in CORE]
        f = path/(day+'.fdf')
        fdmr_py.write_field_file(str(f), reach, 2, n, 1, len(ts), ts[0], 3600, data)
        _, _, _, _, _, _, _, held = fdmr_py.read_field_file(str(f))
        errors = {k: float(np.max(np.abs(np.asarray(v)-np.asarray(next(row[3] for row in data if row[0] == k))))) for k, _, v in held}
        if max(errors.values()) > 1e-6:
            raise ValueError(f'F32 control changed: {errors}')
        receipt.append({'file': str(f), 'sha256': sha(f), 'roundtrip_error': errors, 'knots': len(ts)})
    return receipt


def node_map(old, x, y):
    dist, ix = cKDTree(np.c_[old['x'], old['y']]).query(np.c_[x, y])
    return dist <= 1, ix


def new_bay_geometry(full, keep, old, edge_sets, full_hours):
    cut, used = bm.subset(full, keep)
    remap = np.full(len(full.x), -1, dtype=int)
    remap[used] = np.arange(len(used))
    bound = {tuple(e) for e in meshjoin.boundary_edges(cut.tri).tolist()}
    edges = {}
    for k, es in edge_sets.items():
        mapped = remap[es]
        edges[k] = [e for e in mapped.tolist() if min(e) >= 0 and tuple(sorted(e)) in bound]
    edges['coast'] = remap[meshjoin.join_edges(full.tri, keep)].tolist()
    hours = {t: {k: h[k][used] for k in CORE} for t, h in full_hours.items()}
    same, old_node = node_map(old, cut.x, cut.y)
    kvals = bm.diffusivity(cut, hours)
    kvals[same] = np.asarray(old['diffusivity_m2s'])[old_node[same]]
    g = bm.geometry(cut, 'bay', edges, kvals)
    if 'mouth' in old:
        mouth = copy.deepcopy(old['mouth'])
        old_to_full = cKDTree(np.c_[full.x, full.y]).query(np.c_[old['x'], old['y']])[1]
        old_tri = {tuple(sorted(old_to_full[np.asarray(tri)])): i for i, tri in enumerate(old['triangles'])}
        indices = [old_tri.get(tuple(sorted(tri)), -1) for tri in full.tri[keep]]
        for key in ['inside']:
            if key in mouth:
                value = mouth[key]
                mouth[key] = ''.join(value[i] if i >= 0 else '0' for i in indices)
        if 'bays' in mouth and 'of' in mouth['bays']:
            value = mouth['bays']['of']
            mouth['bays']['of'] = ''.join(value[i] if i >= 0 else '0' for i in indices)
        g['mouth'] = mouth
    if old.get('storage'):
        old_to_new = {int(o): int(n) for n, o in enumerate(old_node) if same[n]}
        if any(s['node'] not in old_to_new for s in old['storage']):
            raise ValueError('Repair would remove an existing Bay storage node')
        g['storage'] = [{**s, 'node': old_to_new[s['node']]} for s in old['storage']]
    return g, hours, used, {'new_nodes': int((~same).sum()), 'existing_node_diffusivity_held': int(same.sum())}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--prior', type=Path, required=True)
    p.add_argument('--additional', type=Path, required=True)
    p.add_argument('--parity', type=Path, required=True)
    p.add_argument('--repair', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    parity_receipt = json.loads((a.parity/'parity.json').read_text())
    if not parity_receipt['all_core_parity_pass']:
        raise ValueError('Unchanged source reconstruction failed; no repaired replay permitted')
    a.out.mkdir(parents=True, exist_ok=False)
    probe, original = a.prior/'probe', a.prior/'input'
    bg = json.loads((probe/'geometry/bay.json').read_text())
    cg = json.loads((probe/'geometry/coast.json').read_text())
    full = bm.Coarse.load(original/'bay/mesh.npz')
    ed = dict(np.load(a.parity/'bay-full-edges.npz'))
    full_hours = {t: dict(np.load(a.parity/'bay-full-corrected'/(stamp(t)+'.npz'))) for t in range(START, END+1, 3600)}
    keep = np.load(a.repair)['keep']
    newg, newh, used, details = new_bay_geometry(full, keep, bg, ed, full_hours)
    old_index = cKDTree(np.c_[full.x, full.y]).query(np.c_[bg['x'], bg['y']])[1]
    oldh = {t: {k: h[k][old_index] for k in CORE} for t, h in full_hours.items()}
    archived = {'bay': published(probe/'bay'), 'coast': published(probe/'coast')}
    donor = {**newg, 'join': newg['edges']['coast'], 'id': 'bay'}
    grid_raw = grid.Grid.load(original/'coast/grid.npz')
    m = cm.build(grid_raw, donor)
    m.depth = np.minimum(m.depth, 100)
    boxes = {file_time(f): f for f in (original/'coast/boxes').glob('*.npz') if file_time(f) >= START}
    boxes.update({file_time(f): f for f in (a.additional/'coast/forecast').glob('*.npz')})
    ts = np.array(sorted(boxes))
    if not np.all(np.diff(ts) == 10800):
        raise ValueError('Original coastal source gap')
    at = {int(t): fields.on_mesh(m, {k: np.load(boxes[t])[k] for k in CORE}) for t in ts}
    tt = np.array(sorted(full_hours))
    raw = fields.between(ts, at, tt)
    seg, cxy = join_parts(m, 15000)
    td, q = bay_flows(donor, m, seg, newh)
    mc = match_crossings(Plane(m.x, m.y, m.tri, m.depth), m.join.tolist(), m.open.tolist(), cxy, raw, tt, td, q, seg)
    newch = mc['data']
    # Historical publication parity uses its archived quantized Bay donor.
    # For causal old/new geometry comparison use rebuilt F32 donors on BOTH.
    olddonor = {**bg, 'join': bg['edges']['coast'], 'id': 'bay'}
    oldm = cm.build(grid_raw, olddonor)
    oldm.depth = np.minimum(oldm.depth, 100)
    oldat = {int(t): fields.on_mesh(oldm, {k: np.load(boxes[t])[k] for k in CORE}) for t in ts}
    oldraw = fields.between(ts, oldat, tt)
    oldseg, oldcxy = join_parts(oldm, 15000)
    oldtd, oldq = bay_flows(olddonor, oldm, oldseg, oldh)
    oldmc = match_crossings(Plane(oldm.x, oldm.y, oldm.tri, oldm.depth), oldm.join.tolist(), oldm.open.tolist(), oldcxy, oldraw, tt, oldtd, oldq, oldseg)
    oldcoast = oldmc['data']
    symmetric_parity = parity(oldcoast, archived['coast'])
    if not all(v['gate_1e_4'] for v in symmetric_parity.values()):
        raise ValueError(f'Symmetric donor parity failed: {symmetric_parity}')
    same, ci = node_map(cg, m.x, m.y)
    k = cm.diffusivity(m, newch)
    k[same] = np.asarray(cg['diffusivity_m2s'])[ci[same]]
    newcg = cm.geometry(m, 'coast', cm.edges(m, 'bay'), k)
    allgeo = {'archived': {'bay': bg, 'coast': cg}, 'reconstructed': {'bay': bg, 'coast': cg}, 'repaired': {'bay': newg, 'coast': newcg}}
    allhours = {'archived': archived, 'reconstructed': {'bay': oldh, 'coast': oldcoast}, 'repaired': {'bay': newh, 'coast': newch}}
    receipt = {'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'source_sha256': sha(Path(__file__)),
               'parity_sha256': sha(a.parity/'parity.json'), 'repair_mapping_sha256': sha(a.repair), 'end': END,
               'diffusivity_policy': 'Existing archived node coefficients held identically across controls; new nodes use unchanged source diffusivity formula over the same337 source hours. No mixing calibration. Production publication may recompute coefficients over its full horizon.',
               'symmetric_donor_parity': symmetric_parity,
               'bay': details, 'coast': {'new_nodes': int((~same).sum()), 'existing_node_diffusivity_held': int(same.sum()), 'max_discharge_miss_m3s': float(np.max(np.abs(mc['after']-mc['target'])))}, 'files': []}
    for branch, geos in allgeo.items():
        dest = a.out/branch
        (dest/'geometry').mkdir(parents=True)
        shutil.copy2(probe/'index.json', dest/'index.json')
        for reach in ['delta', 'canals']:
            os.symlink(probe/reach, dest/reach, target_is_directory=True)
            shutil.copy2(probe/'geometry'/(reach+'.json'), dest/'geometry'/(reach+'.json'))
        for reach in ['bay', 'coast']:
            f = dest/'geometry'/(reach+'.json')
            f.write_text(json.dumps(geos[reach], separators=(',', ':'), allow_nan=False)+'\n')
            receipt['files'].append({'file': str(f), 'sha256': sha(f)})
            receipt['files'].extend(write_core(dest/reach, reach, allhours[branch][reach]))
    np.savez_compressed(a.out/'ownership-mapping.npz', used=used, keep=keep)
    (a.out/'build-receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k: receipt[k] for k in ['bay', 'coast', 'end']}), flush=True)


if __name__ == '__main__':
    main()
