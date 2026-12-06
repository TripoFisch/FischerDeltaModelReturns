"""Reproduce an offline, read-only inventory and exact retained boundary lines.

Default prints a summary. --out writes ONLY a new directory. --check compares
the retained outputs without writing. No downloads, fitting or model execution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import tomllib

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REFERENCES = (
    'docs/design/gate-strait-coast.md', 'regions/sf-bay-delta/bay.toml', 'regions/sf-bay-delta/coast.toml',
    'regions/sf-bay-delta/exchange.toml',
    'tools/validation/gate_operator_ladder/evidence/coarse-mesh.npz',
    'tools/validation/gate_operator_ladder/evidence/mesh-edges.json',
    'tools/validation/gate_operator_ladder/evidence/mesh-source-audit.json',
    'tools/validation/gate_operator_ladder/evidence/geometry-lineage.json',
    'tools/validation/gate_current_followup/evidence/source-receipts.json',
    'tools/validation/gate_adcp_benchmark/evidence/usgs-download-receipt.json',
    'tools/validation/gate_adcp_benchmark/evidence/raw-clock-audit.json',
    'tools/validation/gate_operator_ladder/evidence/historical-forcing-requests.json',
    'tools/validation/coastal_current_contest/plan.json',
    'tools/validation/coastal_join_followup/evidence/seam-ledger.json',
    'tools/validation/bay_nearshore_current_contest/evidence/source-operator/source-metadata.json',
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def boundary(name, geometry, edges, lineage):
    coords = np.column_stack((geometry['lon'], geometry['lat']))
    xy = np.column_stack((geometry['x'], geometry['y']))
    depth = np.asarray(geometry['depth'])
    edges = np.asarray(edges, dtype=int).reshape(-1, 2)
    assert not len(edges) or (edges.min() >= 0 and edges.max() < len(coords))
    vertices = np.unique(edges)
    points = coords[vertices]
    features = [{'type': 'Feature', 'properties': {'cut': name, 'source_edge_index': i,
                'source_nodes': edge.tolist(), 'depth_m': depth[edge].tolist(), 'lineage': lineage,
                'orientation': 'stored endpoint order; not an admitted physical port normal'},
                'geometry': {'type': 'LineString', 'coordinates': coords[edge].tolist()}} for i, edge in enumerate(edges)]
    return {'edges': len(edges), 'vertices': len(vertices),
            'bbox_lonlat': [float(points[:, 0].min()), float(points[:, 1].min()), float(points[:, 0].max()), float(points[:, 1].max())] if len(points) else None,
            'source_depth_range_m': [float(depth[vertices].min()), float(depth[vertices].max())] if len(vertices) else None,
            'length_in_source_metric_coordinates_m': float(np.linalg.norm(xy[edges[:, 1]]-xy[edges[:, 0]], axis=1).sum()),
            'lineage': lineage}, features


def build():
    sources = {}
    for name in REFERENCES:
        snapshot = HERE/'evidence/reference-snapshots'/name
        path = snapshot if snapshot.exists() else REPO/name
        sources[name] = {'sha256': sha(path), 'bytes': path.stat().st_size,
                         'retained_snapshot': str(snapshot.relative_to(HERE)).replace('\\','/') if snapshot.exists() else None}
    remote = load(HERE/'evidence/retained-inputs.json')
    assert remote['source_sha256'] == sha(HERE/'inspect_retained.py')
    receipts = load(REPO/'tools/validation/gate_current_followup/evidence/source-receipts.json')
    assert remote['native']['receipt_sha256'] == sources['tools/validation/gate_current_followup/evidence/source-receipts.json']['sha256']
    for actual, expected in zip(remote['native']['fields'], receipts['fields'], strict=True):
        assert all(actual[k] == expected[k] for k in ('file','bytes','sha256','valid_time_utc','url'))
    assert len(remote['native']['fields']) == 20
    modern = {}
    for receipt in remote['modern']['files'][1:]:
        path = HERE/'evidence/modern-geometry'/Path(receipt['path']).name
        assert sha(path) == receipt['sha256'] and path.stat().st_size == receipt['bytes']
        d = load(path)
        d['depth'] = d['depth_m']
        modern[Path(receipt['path']).stem] = d
    with np.load(REPO/'tools/validation/gate_operator_ladder/evidence/coarse-mesh.npz', allow_pickle=False) as a:
        historical = {k: a[k] for k in ('lon','lat','x','y','depth')}
    old_edges = load(REPO/'tools/validation/gate_operator_ladder/evidence/mesh-edges.json')
    cuts, features = {}, []
    for name, geom, edges, lineage in (
        ('historical_SFBOFS_open_boundary', historical, old_edges['open'], '2017 native geometry; production coarsening with declared modern metric-coordinate bridge'),
        ('historical_coarse_delta_classification', historical, old_edges['delta'], '2017 operator-ladder classification; not a complete Gate ownership cut'),
        ('modern_Bay_to_coast', modern['bay'], modern['bay']['edges']['coast'], '2026 serialized development geometry'),
        ('modern_coast_to_Bay', modern['coast'], modern['coast']['edges']['bay'], '2026 serialized development geometry'),
        ('modern_coast_outer_boundary', modern['coast'], modern['coast']['edges']['open'], '2026 serialized development geometry'),
        ('modern_Bay_to_Delta', modern['bay'], modern['bay']['edges']['delta'], '2026 serialized development geometry'),
    ):
        cuts[name], added = boundary(name, geom, edges, lineage)
        features.extend(added)
    def canonical(group):
        return {tuple(sorted(tuple(c) for c in f['geometry']['coordinates'])) for f in features if f['properties']['cut'] == group}
    assert len(canonical('modern_Bay_to_coast')) == cuts['modern_Bay_to_coast']['edges']
    assert len(canonical('modern_coast_to_Bay')) == cuts['modern_coast_to_Bay']['edges']
    assert canonical('modern_Bay_to_coast') == canonical('modern_coast_to_Bay')
    mouth = tomllib.loads((HERE/'evidence/reference-snapshots/regions/sf-bay-delta/exchange.toml').read_text())['mouth']
    features.append({'type':'Feature','properties':{'cut':'existing_Golden_Gate_parcel_reference',
        'purpose':'Map-chosen parcel crossing line; not a surveyed hydraulic port or two-port Gate ownership partition',
        'inside_point':mouth['inside'],'source':'regions/sf-bay-delta/exchange.toml [mouth]'},
        'geometry':{'type':'LineString','coordinates':mouth['line']}})
    native = remote['native']['fields']
    common = set.intersection(*(set(r['variables']) for r in native))
    finite = {name: {'finite_values': sum(r['finite_value_inventory'][name]['finite'] for r in native),
                     'total_values': sum(r['finite_value_inventory'][name]['total'] for r in native),
                     'minimum': min(r['finite_value_inventory'][name]['minimum'] for r in native),
                     'maximum': max(r['finite_value_inventory'][name]['maximum'] for r in native)}
              for name in ('h','zeta','siglev','temp','salinity','u','v','uwind_speed','vwind_speed')}
    summary = {'scope': 'Input eligibility and exact retained geometry only; no new hydraulic run or observation score.',
               'sources': sources, 'retained_inventory_sha256': sha(HERE/'evidence/retained-inputs.json'),
               'native': {'fields': len(native), 'first_utc': native[0]['valid_time_utc'], 'last_utc': native[-1]['valid_time_utc'],
                          'common_variables': sorted(common), 'finite_value_inventory': finite,
                          'no_vertical_velocity_variable': not bool({'w','ww','omega'} & common),
                          'datum': 'CF geoid labels only; no identified geoid realization, survey epoch or observation datum tie.',
                          'clock': 'Actual UTC Itime/Itime2 from 2013-01-01; nominal hourly snapshots, no acquisition integration endpoints.'},
               'modern': remote['modern'], 'cuts': cuts, 'modern_seam_exact_coordinate_bijection': True,
               'existing_Gate_reference': {'name':mouth['name'],'line_lonlat':mouth['line'],'inside_lonlat':mouth['inside'],
                  'scope':'Existing map-chosen parcel diagnostic line under the bridge, not surveyed replacement-port geometry.'},
               'gate_ports': {'Bay_Gate_cut': 'NOT DECLARED', 'Gate_coast_cut': 'NOT DECLARED',
                              'parent_cell_removal_map': 'NOT DECLARED', 'wet_face_and_layer_overlap_map': 'NOT DECLARED'},
               'eligibility': {'historical_prescribed_boundary_diagnostic': 'conditional: source fields are retained; cuts, remapping, initialization/spinup, datum treatment and density/heat convention must be frozen',
                               'historical_two_way_replacement': 'unavailable: source fields have no responsive Bay/coast hydraulic dynamics',
                               'historical_WCOFS_or_DSM2_substitution': 'not admitted: no matched 2017 coastal forcing or crossing-hour series retained here',
                               'independent_forecast_skill': 'not admitted: February cohort already exposed; retrospective source availability and observation operators remain conditional'},
               'inventory_source_sha256': sha(Path(__file__))}
    return summary, {'type':'FeatureCollection', 'features':features}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.out and args.check:
        parser.error('--out and --check are mutually exclusive')
    inventory, cuts = build()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, value in (('inventory.json', inventory), ('available-cuts.geojson', cuts)):
            (args.out/name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    if args.check:
        assert load(HERE/'evidence/offline/inventory.json') == inventory
        assert load(HERE/'evidence/offline/available-cuts.geojson') == cuts
    print(json.dumps({'passed': True, 'native_fields': inventory['native']['fields'], 'cuts': {k:v['edges'] for k,v in inventory['cuts'].items()},
                      'Gate_ports_declared': False, 'modern_seam_exact_coordinate_bijection': True}))
