"""Independent read-only replay audit: no producer scorer imports or native reruns."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import tarfile

parser = argparse.ArgumentParser()
parser.add_argument('root', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--scores', type=Path)
parser.add_argument('--public', action='store_true', help='Audit the public evidence bundle without forcing or native binaries')
parser.add_argument('--work', type=Path, help='Fresh extraction directory for --public')
args = parser.parse_args()
root = args.root.resolve()
evidence_root = root

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

public_cases = {}
template = None
if args.public:
    if not args.work:
        parser.error('--public requires a fresh --work directory')
    manifest = read(evidence_root / 'manifest.json')
    assert manifest['complete'] and manifest['primary_cases'] == 168 and manifest['component_cases'] == 8
    assert manifest['integrity_repeats'] == 6
    args.work.mkdir(parents=True, exist_ok=False)
    root = args.work.resolve()
    def safe(base, name):
        path = (base / name).resolve()
        assert path.is_relative_to(base), ('unsafe public path', name)
        return path
    for name, item in manifest['artifacts'].items():
        path = safe(evidence_root, name)
        assert path.stat().st_size == item['bytes'] and digest(path) == item['sha256']
    for archive in manifest['archives']:
        source = safe(evidence_root, archive['file'])
        assert digest(source) == archive['sha256']
        with tarfile.open(source, 'r:gz') as bundle:
            assert bundle.getnames() == archive['files']
            for member in bundle.getmembers():
                safe(root, member.name)
                assert member.isfile(), 'non-regular archive member'
            bundle.extractall(root, filter='data')
    for name, item in manifest['files'].items():
        path = safe(root, name)
        assert path.stat().st_size == item['bytes'] and digest(path) == item['sha256']
    index = read(root / 'public-cases.json')
    for entry in index:
        key = (entry['group'], entry['case']['name'])
        assert key not in public_cases
        public_cases[key] = entry
    assert sum(group == 'primary' for group, _ in public_cases) == 176
    assert sum(group == 'integrity' for group, _ in public_cases) == 6
    template = read(root / 'common-spec-template.json')
    if args.scores is None:
        args.scores = evidence_root / 'results.json'

def vectors(rows):
    values = []
    for row in rows:
        bay, coast = row['meshes']
        gate = row['golden_gate']
        values.append({
            'current_outside_gate': (bay['in_water'] - bay['inside_mouth'] + coast['in_water']) / 4096,
            'coast_current': coast['in_water'] / 4096,
            'delta_current': row['networks'][0]['in_water'] / 4096,
            'stored_fraction': sum(sum(mesh['diagnostics']['stored_mass']) for mesh in row['meshes']) / 4096,
            **{key + '_current': gate['now_' + key] / 4096 for key in ('san_pablo', 'suisun_carquinez')},
            **{key + '_ever': gate['ever_' + key] / 4096 for key in ('san_pablo', 'suisun_carquinez')},
            **{key: gate[key] / 4096 for key in ('ever_exited', 'ever_returned')},
        })
    return values

def tagged(left, right):
    lm = {int(p[0]): p[1:] for p in left}
    rm = {int(p[0]): p[1:] for p in right}
    common = sorted(lm.keys() & rm.keys())
    ds = [math.hypot(lm[tag][0]-rm[tag][0], lm[tag][1]-rm[tag][1]) for tag in common]
    return {'paired_tags': len(common), 'left_only': len(lm.keys()-rm.keys()),
            'right_only': len(rm.keys()-lm.keys()),
            'mean_m': statistics.fmean(ds) if ds else None,
            'rms_m': math.sqrt(statistics.fmean(d*d for d in ds)) if ds else None,
            'max_m': max(ds) if ds else None}

specifications = {}
spec_paths = sorted((root / 'receipts').glob('*.json')) if args.public else [p / 'receipt.json' for p in sorted(root.glob('*-specs*'))]
for path in spec_paths:
    if path.is_file():
        value = read(path)
        if 'fields' in value and 'cases' in value and 'cohort' in value:
            specifications[digest(path)] = (path, value)

registry = {}
for path, spec in specifications.values():
    for field, wanted in spec['fields'].items():
        if field in registry:
            assert registry[field] == wanted, ('forcing changed between cohorts', field)
        registry[field] = wanted
if not args.public:
    for field, wanted in registry.items():
        assert digest(Path(field)) == wanted, ('forcing no longer matches declared inputs', field)

ledger_keys = ('in_water', 'canal_in_water', 'canal_exported', 'network_to_sea', 'mesh_to_sea',
               'exported', 'diverted', 'lost_at_join', 'unsupported_at_join')
raw = {}
provenance = []
counts = 0
execution_cases = 0
duplicate_case_rows = 0
closure_max = 0.0
exterior_max = 0.0
execution_paths = sorted((root / 'receipts').glob('*.json')) if args.public else [p / 'execution.json' for p in sorted(root.glob('*-runs*'))]
for path in execution_paths:
    if not path.is_file():
        continue
    execution = read(path)
    if not execution.get('success') or 'spec_receipt_sha256' not in execution:
        continue
    directory = path.parent
    spec_path, specification = specifications[execution['spec_receipt_sha256']]
    cases = {case['name']: case for case in specification['cases']}
    assert len(cases) == len(execution['cases'])
    for done in execution['cases']:
        case = cases[done['name']]
        if args.public:
            group = 'integrity' if specification['cohort'] == 'integrity' else 'primary'
            entry = public_cases[group, case['name']]
            assert entry['case'] == case
            compact = read(safe(root, entry['compact_spec']))
            assert compact['template_sha256'] == digest(root / 'common-spec-template.json')
            spec = dict(template)
            spec.update(compact['overrides'])
            encoded = (json.dumps(spec, separators=(',', ':'), allow_nan=False) + '\n').encode()
            assert hashlib.sha256(encoded).hexdigest() == compact['original_spec_sha256'] == case['sha256'] == done['spec_sha256']
            assert case['binary_sha256'] == done['binary_sha256']
            output = safe(root, entry['raw'])
            assert digest(output) == entry['raw_sha256']
        else:
            spec = read(Path(case['file']))
            assert digest(Path(case['file'])) == case['sha256'] == done['spec_sha256']
            assert digest(Path(case['binary'])) == case['binary_sha256'] == done['binary_sha256']
            output = directory / (case['name'] + '.jsonl')
        assert [m['id'] for m in spec['meshes']] == ['bay', 'coast']
        assert spec['networks'][0]['id'] == 'delta'
        assert spec['parcels'] == 4096 and spec['seed'] == case['seed']
        assert done['exit_code'] == 0
        assert digest(output) == done['output_sha256']
        rows = [json.loads(line) for line in output.read_text().splitlines()]
        assert len(rows) == case['duration_h'] == int((spec['end']-spec['start'])/3600)
        previous_gate = None
        for hour, row in enumerate(rows, 1):
            assert row['hours'] == hour and row['t'] == spec['start'] + 3600*hour
            assert row['released'] == 4096
            assert all(math.isfinite(row[k]) and row[k] >= 0 for k in ledger_keys)
            closure = abs(math.fsum(row[k] for k in ledger_keys)-4096)
            closure_max = max(closure_max, closure)
            assert closure <= 1e-6 and math.isfinite(row['accounted']) and abs(row['accounted']-4096) <= 1e-6
            assert row['lost_at_join'] == row['unsupported_at_join'] == 0
            gate = row['golden_gate']
            assert gate['sample_s'] == 300 and 0 <= gate['ever_returned'] <= gate['ever_exited'] <= 4096
            if previous_gate is not None:
                for key in ('ever_exited', 'ever_returned', 'exit_crossings', 'return_crossings', 'ever_san_pablo', 'ever_suisun_carquinez'):
                    assert gate[key] >= previous_gate[key]
            previous_gate = gate
            assert sum(m['in_water'] for m in row['meshes']) + sum(n['in_water'] for n in row['networks']) == row['in_water'] + row['canal_in_water']
            exterior_max = max(exterior_max, row['mesh_to_sea'])
            for mesh in row['meshes']:
                diag = mesh['diagnostics']
                assert diag['wet_count'] == mesh['in_water']
                assert len(diag['stored_mass']) == len(diag['stored_water'])
                assert all(math.isfinite(x) and x >= 0 for x in diag['stored_mass'] + diag['stored_water'])
                assert math.fsum(diag['stored_mass']) <= mesh['in_water']
                assert diag['snapshot'] == (hour in spec['snapshot_hours'])
                points = diag['tagged_xy']
                assert len({p[0] for p in points}) == len(points)
                assert all(len(p) == 3 and int(p[0]) == p[0] and 1 <= p[0] <= 128 and all(math.isfinite(v) for v in p) for p in points)
                if not diag['snapshot']:
                    assert points == []
        if case['name'] in raw:
            assert rows == raw[case['name']][1], ('repeated identity-check replay differs', case['name'])
            duplicate_case_rows += len(rows)
        raw[case['name']] = (case, rows, vectors(rows))
        assert all(math.isfinite(x) and 0 <= x <= 1 for value in raw[case['name']][2] for x in value.values())
        execution_cases += 1
        counts += len(rows)
    provenance.append({'execution': str(path), 'sha256': digest(path), 'specification': str(spec_path),
                       'specification_sha256': digest(spec_path), 'cases': len(cases)})

checks = 0
max_discrepancy = 0.0
if args.scores:
    result = read(args.scores)
    assert result['case_count'] == len(result['cases'])
    for case in result['cases']:
        metadata, rows, values = raw[case['name']]
        for key in ('branch', 'site', 'phase_hour', 'mode', 'seed', 'inner_s', 'storage', 'duration_h'):
            assert case[key] == metadata[key]
        assert case['max_stored_fraction'] == max(value['stored_fraction'] for value in values)
        for hour, panel in case['panels'].items():
            for key, value in values[int(hour)-1].items():
                assert abs(value-panel[key]) < 1e-12
                checks += 1
    for comparison in result['timestep_comparisons'] + result['paired_repair_comparisons'] + result['storage_on_off_comparisons']:
        _, left, lv = raw[comparison['left']]
        _, right, rv = raw[comparison['right']]
        assert len(left) == len(right) and all(a['t'] == b['t'] for a, b in zip(left, right))
        for metric, expected in comparison['fractions'].items():
            differences = [a[metric]-b[metric] for a, b in zip(lv, rv)]
            independent = {'time_mean_absolute': statistics.fmean(abs(d) for d in differences),
                           'maximum_absolute': max(abs(d) for d in differences),
                           'mean_signed': statistics.fmean(differences)}
            independent.update({'panel_' + str(h): differences[h-1] for h in (72, 168, len(left))})
            wanted = {key: expected[key] for key in ('time_mean_absolute', 'maximum_absolute', 'mean_signed')}
            wanted.update({'panel_' + k: value for k, value in expected['panels_signed'].items()})
            for key, value in independent.items():
                discrepancy = abs(value-wanted[key])
                assert discrepancy < 1e-12, (comparison['left'], metric, key)
                max_discrepancy = max(max_discrepancy, discrepancy)
                checks += 1
        if 'failed_fraction_screens' in comparison:
            observed_failures = {metric for metric in comparison['fractions']
                if statistics.fmean(abs(a[metric]-b[metric]) for a, b in zip(lv, rv)) > 0.005}
            assert observed_failures == set(comparison['failed_fraction_screens'])
        for index, mesh in enumerate(('bay', 'coast')):
            spatial = comparison['spatial'][mesh]
            assert spatial['total_hours'] == len(left)
            assert [s['hour'] for s in spatial['tagged_snapshots']] == [r['hours'] for r in left if r['meshes'][index]['diagnostics']['snapshot']]
            independent = []
            x_quantile, y_quantile, covariance = [], [], []
            for a, b in zip(left, right):
                ld, rd = a['meshes'][index]['diagnostics'], b['meshes'][index]['diagnostics']
                if ld['wet_count'] and rd['wet_count']:
                    independent.append(math.hypot(ld['center_xy'][0]-rd['center_xy'][0], ld['center_xy'][1]-rd['center_xy'][1]))
                    x_quantile.append(statistics.fmean(abs(x-y) for x, y in zip(a['meshes'][index]['x_quantiles'], b['meshes'][index]['x_quantiles'])))
                    y_quantile.append(statistics.fmean(abs(x-y) for x, y in zip(ld['y_quantiles'], rd['y_quantiles'])))
                    dc = [x-y for x, y in zip(ld['covariance_xy'], rd['covariance_xy'])]
                    covariance.append(math.sqrt(dc[0]*dc[0] + 2*dc[1]*dc[1] + dc[2]*dc[2]))
                if ld['snapshot']:
                    observed = tagged(ld['tagged_xy'], rd['tagged_xy'])
                    wanted = next(s for s in spatial['tagged_snapshots'] if s['hour'] == a['hours'])
                    for key, value in observed.items():
                        if value is None:
                            assert wanted[key] is None
                        else:
                            discrepancy = abs(value-wanted[key])
                            assert discrepancy < 1e-8, (mesh, key, value, wanted[key])
                            max_discrepancy = max(max_discrepancy, discrepancy)
                        checks += 1
            assert spatial['common_wet_hours'] == len(independent)
            if independent:
                for key, value in (('centroid_distance_mean_m', statistics.fmean(independent)),
                                   ('centroid_distance_max_m', max(independent)),
                                   ('x_quantile_distance_mean_m', statistics.fmean(x_quantile)),
                                   ('y_quantile_distance_mean_m', statistics.fmean(y_quantile)),
                                   ('covariance_frobenius_mean_m2', statistics.fmean(covariance))):
                    discrepancy = abs(value-spatial[key])
                    assert math.isclose(value, spatial[key], rel_tol=1e-12, abs_tol=1e-8)
                    max_discrepancy = max(max_discrepancy, discrepancy)
                    checks += 1
            else:
                assert all(spatial[key] is None for key in ('centroid_distance_mean_m', 'centroid_distance_max_m',
                    'x_quantile_distance_mean_m', 'y_quantile_distance_mean_m', 'covariance_frobenius_mean_m2'))

    lookup = {(case['branch'], case['site'], case['phase_hour'], case['mode'], case['seed'], case['inner_s'], case['storage']): values
              for case, _, values in raw.values()}
    for ensemble in result['three_seed_mean_timestep_comparisons']:
        coarse, fine = ensemble['steps_s']
        assert ensemble['seeds'] == [2027, 2028, 2029]
        runs = {step: [lookup[(ensemble['branch'], ensemble['site'], 0, 'diffusive', seed, step, True)]
                       for seed in ensemble['seeds']] for step in (coarse, fine)}
        failures = set()
        for metric, expected in ensemble['fractions'].items():
            means = {step: [statistics.fmean(run[hour][metric] for run in runs[step]) for hour in range(336)] for step in (coarse, fine)}
            delta = [a-b for a, b in zip(means[coarse], means[fine])]
            independent = {'time_mean_absolute': statistics.fmean(abs(d) for d in delta),
                           'maximum_absolute': max(abs(d) for d in delta), 'mean_signed': statistics.fmean(delta)}
            if independent['time_mean_absolute'] > 0.005:
                failures.add(metric)
            for key, value in independent.items():
                discrepancy = abs(value-expected[key])
                assert discrepancy < 1e-12
                max_discrepancy = max(max_discrepancy, discrepancy)
                checks += 1
            for hour, value in expected['panels_signed'].items():
                assert abs(value-delta[int(hour)-1]) < 1e-12
                checks += 1
        assert failures == set(ensemble['failed_fraction_screens'])

summary = {'success': True, 'complete_cohorts': provenance, 'unique_case_names': len(raw),
           'executed_cases_including_identity_repeats': execution_cases,
           'hourly_ledgers_including_identity_repeats': counts, 'duplicate_identity_replay_rows': duplicate_case_rows,
           'field_files_checked': 0 if args.public else len(registry),
           'field_hash_declarations_compared': len(registry),
           'native_files_hashed': not args.public,
           'scope': 'Public score and specification reproduction; no forcing or native re-execution' if args.public else 'Compute-side raw evidence audit including forcing and binary hashes; no native re-execution',
           'max_mass_closure_error': closure_max,
           'max_physical_mesh_export_mass': exterior_max, 'comparison_scalars_checked': checks,
           'max_comparison_discrepancy': max_discrepancy,
           'audit_source_sha256': digest(Path(__file__)),
           'score_sha256': digest(args.scores) if args.scores else None}
args.output.write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary))
