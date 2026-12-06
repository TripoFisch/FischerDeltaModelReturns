"""Package compact immutable paired evidence and a standalone replay bundle."""
import csv
import gzip
import hashlib
import json
import tarfile
from pathlib import Path


def record(path, name):
    return {'path': name, 'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def run(here):
    out = here / 'evidence'
    block_manifest = []
    for start in range(0, 32, 4):
        name = f'paired-cells-{start:02d}-{start + 3:02d}.tar.gz'
        with tarfile.open(out / name, 'w:gz') as archive:
            for tid in range(start, start + 4):
                path = here / 'review-work' / f'ladder-pairs-{tid:02d}.npz'
                archive.add(path, arcname=path.name, recursive=False)
                r = record(path, path.name)
                block_manifest.append({'archive': name, 'member': path.name, 'bytes': r['bytes'], 'sha256': r['sha256']})
    (out / 'paired-block-manifest.json').write_text(json.dumps(block_manifest, indent=2) + '\n')
    result = json.loads((out / 'results.json').read_text())
    panels = []
    for quality, cases in result['cell_panels'].items():
        for case, events in cases.items():
            for event, groups in events.items():
                for depth, p in [('all_depths', groups['all_depths']), *groups['depths'].items()]:
                    panels.append(('cell', quality, case, event, depth, p))
    for quality, views in result['view_panels'].items():
        for view, data in views.items():
            for event, groups in data['events'].items():
                for group, p in groups.items():
                    panels.append(('view', quality, view, event, group, p))
    rows, harms = [], []
    for kind, quality, case, event, group, panel in panels:
        for method, metrics in panel.get('methods', {}).items():
            row = {'kind': kind, 'quality': quality, 'case': case, 'event': event, 'group': group, 'method': method,
                   'pairs': panel['pairs'], 'profiles': panel['profiles'], 'transects': panel['transects'], **metrics}
            for reference in ('zero', 'native', 'uniform_native', 'physical_first_patch', 'native_on_same_kernel'):
                for metric in ('vector_rmse_m_s', 'equal_profile_rmse_m_s', 'equal_transect_rmse_m_s'):
                    row[metric + '_minus_' + reference] = metrics[metric] - panel['methods'][reference][metric] if reference in panel['methods'] else ''
            rows.append(row)
            if kind == 'cell' and quality == 'all_finite' and case in ('all_common', 'sigma_common') and event.startswith('transect_') and group in ('all_depths', '30-60 m'):
                for reference in ('zero', 'native', 'uniform_native'):
                    if reference == method or reference not in panel['methods']:
                        continue
                    for metric in ('vector_rmse_m_s', 'equal_profile_rmse_m_s'):
                        difference = metrics[metric] - panel['methods'][reference][metric]
                        if difference > 0:
                            harms.append({'case': case, 'event': event, 'depth': group, 'method': method, 'reference': reference, 'metric': metric, 'difference_m_s': difference})
    with gzip.open(out / 'all-panel-metrics.csv.gz', 'wt', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / 'transect-harms.json').write_text(json.dumps(harms, indent=2) + '\n')
    prior = json.loads((out / 'prior-native-geometry-audit.json').read_text())
    receipts = json.loads((out / 'prior-source-receipts.json').read_text())['fields']
    hours = json.loads((out / 'hour-audit.json').read_text())
    geometry = {row['geometry_sha256'] for row in prior.values()}
    assert len(geometry) == 1 and len(prior) == len(receipts) == 20
    for r in receipts:
        assert r['file'] in prior
        if r['file'] in hours:
            assert r['sha256'] == hours[r['file']]['sha256']
    lineage = {'passed': True, 'retained_hours': 20, 'hours_used_in_nominal_ladder': len(hours), 'prior_geometry_sha256': next(iter(geometry)),
               'proof': 'Prior native loader hashed lon/lat/nv/h/siglev at every retained hour and rejected any change; all 20 prior receipts agree. New ladder checks each used complete-file SHA against those same original receipts. The extra 12 UTC field was required by the preceding +30 minute probe and is not needed by this nominal-only ladder.',
               'new_native_operator_max_difference': json.loads((out / 'inventory.json').read_text())['native_operator_max_difference']}
    (out / 'geometry-lineage.json').write_text(json.dumps(lineage, indent=2) + '\n')
    excluded = {'manifest.json', 'delivery-manifest.json', 'reproduction-support.tar.gz', 'reproduction.log', 'reproduction-check.json'}
    payload = sorted([p for p in here.iterdir() if p.is_file()] + [p for p in out.iterdir() if p.is_file() and p.name not in excluded])
    items = [record(p, p.relative_to(here).as_posix()) for p in payload]
    assert all(r['bytes'] < 8_000_000 for r in items)
    (out / 'manifest.json').write_text(json.dumps({'schema': 1, 'files': items}, indent=2) + '\n')
    with tarfile.open(out / 'reproduction-support.tar.gz', 'w:gz') as archive:
        for path in [*payload, out / 'manifest.json']:
            if path.name.startswith('paired-cells-') or path.name == 'operator-witnesses.json.gz':
                continue
            archive.add(path, arcname=(Path('gate_operator_ladder') / path.relative_to(here)).as_posix(), recursive=False)
    downloads = [out / 'reproduction-support.tar.gz', out / 'operator-witnesses.json.gz', *sorted(out.glob('paired-cells-*.tar.gz'))]
    delivery = {'usage': 'Extract support bundle, then save operator-witnesses.json.gz and all eight paired-cell archives in gate_operator_ladder/evidence; run python reproduce.py.',
                'downloads': [record(p, p.name) for p in downloads]}
    assert all(r['bytes'] < 8_000_000 for r in delivery['downloads'])
    (out / 'delivery-manifest.json').write_text(json.dumps(delivery, indent=2) + '\n')
    print(json.dumps({'manifest_files': len(items), 'panel_rows': len(rows), 'harm_rows': len(harms),
                      'largest_download_bytes': max(r['bytes'] for r in delivery['downloads']), 'support': delivery['downloads'][0]}, indent=2))


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
