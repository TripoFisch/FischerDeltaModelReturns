"""Build an isolated baseline production mesh from retained historical geometry."""
import hashlib
import json
import sys
import tomllib
from pathlib import Path

import h5py
import numpy as np
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'production' / 'python'))
from fdmr_plugins.fvcom import mesh

PLAN_SHA = 'a3e00fb3709bf7061c951e4668363d44c5a018d22ea680123e0d36db0f909898'
PRIOR = Path('/srv/fdmr-compute/research/gate-current-followup-20261206x')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def run(root):
    assert sha(HERE / 'plan.json') == PLAN_SHA
    receipts = json.loads((PRIOR / 'evidence' / 'source-receipts.json').read_text())
    first = receipts['fields'][0]
    path = PRIOR / 'originals' / first['file']
    assert sha(path) == first['sha256']
    names = ('lon', 'lat', 'x', 'y', 'nv', 'h', 'art1', 'siglev')
    with netcdf_file(path, mmap=False) as f:
        data = {k: np.array(f.variables[k].data) for k in names}
        attrs = {k: {a: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v)
                     for a, v in f.variables[k]._attributes.items()} for k in (*names, 'time', 'u', 'v', 'zeta')}
        global_attrs = {k: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v) for k, v in f._attributes.items()}
    sigma = -data['siglev'].astype(float)
    shared = np.allclose(sigma, sigma[:, :1], atol=1e-5)
    even = np.allclose(np.diff(sigma, axis=0), 1 / (len(sigma) - 1), atol=1e-6)
    assert shared and even, 'Frozen production sigma assumptions fail; do not silently substitute a column'
    fine = mesh.Fine(x=data['x'].astype(float), y=data['y'].astype(float),
                     lon=(data['lon'].astype(float) + 180) % 360 - 180, lat=data['lat'].astype(float),
                     tri=data['nv'].astype(int).T - 1, depth=data['h'].astype(float), node_area=data['art1'].astype(float))
    amendment = json.loads((HERE / 'coordinate-bridge-amendment.json').read_text())
    recent = Path(amendment['retained_metric_template'])
    assert sha(recent) == amendment['retained_metric_template_sha256']
    with h5py.File(recent) as f:
        for key in ('lon', 'lat', 'nv', 'h'):
            assert np.array_equal(data[key], f[key][:]), f'Coordinate bridge identity failed: {key}'
        fine.x, fine.y = f['x'][:].astype(float), f['y'][:].astype(float)
    assert np.isfinite(fine.x).all() and np.isfinite(fine.y).all() and np.ptp(fine.x) > 1000 and np.ptp(fine.y) > 1000
    config_path = HERE / 'production' / 'regions' / 'sf-bay-delta' / 'bay.toml'
    config = tomllib.loads(config_path.read_text())
    m = config['mesh']
    keep = np.all(fine.lon[fine.tri] < m['east_of'], axis=1)
    if 'west_of' in m:
        keep &= np.all(fine.lon[fine.tri] > m['west_of'], axis=1)
    land = mesh.on_land(fine, [x['outline'] for x in m.get('land', [])])
    keep &= ~land
    repairs = []
    coarse = mesh.coarsen(fine, keep, m['k'], m['min_m'], m['max_m'], m.get('native_m2'), repairs)
    coarse.save(root / 'evidence' / 'coarse-mesh.npz')
    edges = mesh.classify(coarse, m['open_sea'], m.get('handoffs', []))
    save(root / 'evidence' / 'mesh-edges.json', edges)
    save(root / 'evidence' / 'production-config.json', {'mesh': m, 'views': config['views'], 'config_sha256': sha(config_path)})
    ids = coarse.el_owner >= 0
    cx, cy = fine.x[fine.tri].mean(axis=1), fine.y[fine.tri].mean(axis=1)
    distance = np.hypot(cx[ids] - coarse.x[coarse.el_owner[ids]], cy[ids] - coarse.y[coarse.el_owner[ids]])
    near_gate = (fine.lon > -122.53) & (fine.lon < -122.42) & (fine.lat > 37.77) & (fine.lat < 37.86)
    lon, lat = fine.lon[near_gate], fine.lat[near_gate]
    local = np.column_stack(((lon - lon.mean()) * np.pi / 180 * 6371000 * np.cos(np.deg2rad(lat.mean())),
                             (lat - lat.mean()) * np.pi / 180 * 6371000))
    xy = np.column_stack((fine.x[near_gate] - fine.x[near_gate].mean(), fine.y[near_gate] - fine.y[near_gate].mean()))
    axis, _, _, _ = np.linalg.lstsq(local, xy, rcond=None)
    summary = {'plan_sha256': PLAN_SHA, 'source_file': first['file'], 'source_sha256': first['sha256'],
               'source_format': 'netCDF classic, explicitly decoded historical bridge', 'source_attributes': attrs, 'global_attributes': global_attrs,
               'coordinate_bridge_amendment_sha256': sha(HERE / 'coordinate-bridge-amendment.json'),
               'metric_template_sha256': sha(recent), 'metric_xy_from_geographic_EN_jacobian': axis.T.tolist(),
               'metric_axis_fit_max_residual_m': float(np.linalg.norm(xy - local @ axis, axis=1).max()),
               'fine_nodes': len(fine.x), 'fine_faces': len(fine.tri), 'coarse_nodes': len(coarse.x), 'coarse_faces': len(coarse.tri),
               'fine_faces_retained': int(keep.sum()), 'fine_faces_assigned': int(ids.sum()), 'land_cut_faces': int(land.sum()),
               'empty_patches_with_nearest_face_fallback': int(np.sum(coarse.el_near >= 0)),
               'patch_centroid_distance_m': dict(zip(('min', 'median', 'p95', 'max'), np.quantile(distance, [0, .5, .95, 1]).tolist())),
               'sigma_shared_all_nodes': bool(shared), 'sigma_even_width': bool(even), 'sigma_max_node_range': float(np.ptp(sigma, axis=1).max()),
               'sigma_width_range': [float(np.diff(sigma, axis=0).min()), float(np.diff(sigma, axis=0).max())],
               'production_rounded_sigma': np.round(sigma[:, 0], 6).tolist(), 'repair_round_records': repairs,
               'edges': {k: len(v) for k, v in edges.items()}}
    save(root / 'evidence' / 'mesh-source-audit.json', summary)
    sources = {p.relative_to(HERE / 'production').as_posix(): {'bytes': p.stat().st_size, 'sha256': sha(p)}
               for p in (HERE / 'production').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    save(root / 'evidence' / 'production-source-hashes.json', sources)
    print(json.dumps({k: v for k, v in summary.items() if k not in ('source_attributes', 'global_attributes', 'repair_round_records')}, indent=2))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
