"""Independent stdlib-only check of the frozen nearshore raw traces and scores.

Reads no research scorer implementation. Writes only one JSON receipt to stdout.
"""
from pathlib import Path
import collections
import hashlib
import json
import math
import statistics
import sys

root = Path(sys.argv[1])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
first = json.loads((root / 'specs-g2/receipt.json').read_text())
amended = json.loads((root / 'specs-g4/receipt.json').read_text())
score = json.loads((root / 'results/scored-g2/results.json').read_text())
curves = json.loads((root / 'results/scored-g2/curves.json').read_text())
ledger_keys = ('in_water', 'canal_in_water', 'canal_exported', 'network_to_sea',
               'mesh_to_sea', 'exported', 'diverted', 'lost_at_join', 'unsupported_at_join')
cases = collections.Counter()
primary = {}
hourly_ledgers = existing_checks = extra_checks = aggregate_checks = 0
maximum_residual = maximum_exterior = maximum_lost = maximum_unsupported = 0.
maximum_difference = 0.


def measure(row):
    mass = row['released']
    bay, coast = row['meshes']
    gate = row['golden_gate']
    outside = (bay['in_water'] - bay['inside_mouth'] + coast['in_water']) / mass
    return dict(current_outside_gate=outside,
                outside_or_exited_model=outside + row['mesh_to_sea'] / mass,
                ever_exited=gate['ever_exited'] / mass, ever_returned=gate['ever_returned'] / mass,
                coast_current=coast['in_water'] / mass, outer_model_loss=row['mesh_to_sea'] / mass,
                coast_entry_gross_mass=coast['released'], coast_return_gross_mass=coast['handed_on'],
                suisun_carquinez_current=gate['now_suisun_carquinez'] / mass,
                suisun_carquinez_ever=gate['ever_suisun_carquinez'] / mass,
                san_pablo_current=gate['now_san_pablo'] / mass,
                delta_current=row['networks'][0]['in_water'] / mass,
                lost_at_join=row['lost_at_join'], unsupported_at_join=row['unsupported_at_join'],
                diverted=row['diverted'] / mass,
                accounted_mass_error=math.fsum(row[k] for k in ledger_keys) - mass)


def equal(actual, expected):
    global maximum_difference
    assert math.isfinite(actual) and math.isfinite(expected)
    difference = abs(actual - expected)
    maximum_difference = max(maximum_difference, difference)
    assert difference < 1e-12, (actual, expected)


spec_hashes = 0
for batch, records in [('replays-g1', first['cases']), ('replays-g2', amended['cases'])]:
    for case in records:
        assert sha(Path(case['file'])) == case['sha256']
        spec_hashes += 1
        path = root / 'results' / batch / (case['name'] + '.jsonl')
        raw = path.read_bytes()
        rows = [json.loads(line) for line in raw.splitlines()]
        assert [x['hours'] for x in rows] == list(range(1, int(case['duration_h']) + 1))
        cases[batch] += 1
        previous = None
        for row in rows:
            hourly_ledgers += 1
            assert row['released'] == 4096
            assert all(math.isfinite(row[k]) and row[k] >= 0 for k in ledger_keys)
            maximum_residual = max(maximum_residual, abs(math.fsum(row[k] for k in ledger_keys) - row['released']))
            maximum_exterior = max(maximum_exterior, row['mesh_to_sea'])
            maximum_lost = max(maximum_lost, row['lost_at_join'])
            maximum_unsupported = max(maximum_unsupported, row['unsupported_at_join'])
            gate = row['golden_gate']
            assert 0 <= gate['ever_returned'] <= gate['ever_exited'] <= row['released']
            assert gate['return_crossings'] <= gate['exit_crossings']
            assert gate['exit_crossings'] >= gate['ever_exited']
            if previous:
                assert all(gate[k] >= previous[k] for k in ('ever_exited', 'ever_returned', 'exit_crossings', 'return_crossings'))
            previous = gate
        if batch == 'replays-g2' or case['branch'] != 'reconstructed':
            primary[case['name']] = (case, rows, hashlib.sha256(raw).hexdigest())

for case in score['cases']:
    spec, rows, digest = primary[case['name']]
    assert digest == case['source_sha256']
    curve = curves[case['name']]
    assert curve['hours'] == [x['hours'] for x in rows]
    for row, reported in ([(rows[int(float(h)) - 1], v) for h, v in case['panels'].items()]
                          + list(zip(rows, curve['values']))):
        actual = measure(row)
        for key, value in reported.items():
            equal(value, actual[key])
            if key == 'outside_or_exited_model':
                extra_checks += 1
            else:
                existing_checks += 1

for site, modes in score['summary'].items():
    for mode, group in modes.items():
        for branch in ('archived', 'reconstructed', 'repaired'):
            for hour, panel in group[branch].items():
                selected = [c['panels'][hour] for c in score['cases']
                            if c['site'] == site and c['mode'] == mode and c['branch'] == branch]
                for metric, stats in panel.items():
                    values = [c[metric] for c in selected]
                    expected = dict(mean=statistics.fmean(values), min=min(values), max=max(values))
                    for key, value in stats.items():
                        equal(value, expected[key]); aggregate_checks += 1
        selected = [c for c in score['paired'] if c['site'] == site and c['mode'] == mode]
        for metric, stats in group['paired_day7'].items():
            values = [c['repair_minus_symmetric_control']['168'][metric] for c in selected]
            expected = dict(mean=statistics.fmean(values), min=min(values), max=max(values),
                            positive=sum(v > 0 for v in values), negative=sum(v < 0 for v in values),
                            zero=sum(v == 0 for v in values))
            for key, value in stats.items():
                equal(value, expected[key]); aggregate_checks += 1

lookup = {c['name']: c for c in score['cases']}
for pair in score['paired']:
    prefix = f"{pair['site']}-{pair['phase_hour']:02}-{pair['mode']}-{pair['seed']}-"
    for column, left, right in [('repair_minus_symmetric_control', 'repaired', 'reconstructed'),
                                 ('symmetric_control_minus_archive', 'reconstructed', 'archived')]:
        for hour, panel in pair[column].items():
            for metric, value in panel.items():
                equal(value, lookup[prefix + left]['panels'][hour][metric] - lookup[prefix + right]['panels'][hour][metric])
                aggregate_checks += 1

old_specs = {c['name']: c for c in first['cases']}
for case in amended['cases']:
    before = json.loads(Path(old_specs[case['name']]['file']).read_text())
    after = json.loads(Path(case['file']).read_text())
    for a, b in zip(before['meshes'], after['meshes']):
        a['days'] = [Path(p).name for p in a['days']]
        b['days'] = [Path(p).name for p in b['days']]
    assert before == after
unchanged_files = 0
for branch in ('archived', 'repaired'):
    for path in (root / 'results/branches-g1' / branch).rglob('*'):
        if path.is_file():
            assert sha(path) == sha(root / 'results/branches-g3' / path.relative_to(root / 'results/branches-g1'))
            unchanged_files += 1
assert sha(Path(first['binary'])) == first['binary_sha256'] == amended['binary_sha256']
assert maximum_residual == maximum_exterior == maximum_lost == maximum_unsupported == 0.

zero_diffusion = {branch: [measure(rows[167])['current_outside_gate'] for c, rows, _ in primary.values()
                          if c['branch'] == branch and c['site'] == 'richmond_deep' and c['mode'] == 'advection']
                  for branch in ('archived', 'reconstructed', 'repaired')}
unchanged_day7 = {key: sum(pair['repair_minus_symmetric_control']['168'][key] == 0 for pair in score['paired'])
                 for key in ('current_outside_gate', 'ever_exited', 'ever_returned')}
receipt = dict(passed=True, audit_source_sha256=sha(Path(__file__)), root=str(root),
               raw_cases=dict(cases), total_cases=sum(cases.values()), hourly_ledgers=hourly_ledgers,
               primary_cases=len(primary), existing_primary_scalar_checks=existing_checks,
               supported_exterior_metric_checks=extra_checks, aggregate_pair_scalar_checks=aggregate_checks,
               maximum_scalar_discrepancy=maximum_difference, maximum_mass_residual=maximum_residual,
               maximum_exterior_loss=maximum_exterior, maximum_lost=maximum_lost, maximum_unsupported=maximum_unsupported,
               spec_hashes_checked=spec_hashes, amended_only_field_paths=64, unchanged_branch_files=unchanged_files,
               day7_exactly_unchanged_pairs=unchanged_day7, richmond_zero_diffusion_day7=zero_diffusion,
               binary_sha256=first['binary_sha256'], source_hashes={str(p.relative_to(root)): sha(p) for p in
                    [root/'specs-g2/receipt.json', root/'specs-g4/receipt.json', root/'results/scored-g2/results.json', root/'results/scored-g2/curves.json']},
               scope='Independent stdlib arithmetic, support, finite/sign, mass, event-count and frozen-control checks. No scorer imports, no experiment reruns, no environmental accuracy claim.')
print(json.dumps(receipt, indent=2))
