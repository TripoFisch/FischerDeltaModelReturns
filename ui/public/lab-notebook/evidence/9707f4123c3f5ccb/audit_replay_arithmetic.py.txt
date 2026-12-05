"""Independent stdlib audit of saved replay histories; no physics reruns."""
import hashlib
import json
import math
from pathlib import Path
import statistics

ROOT = Path('/srv/fdmr-compute/research/nearshore-join-20261204g')
RESULT = ROOT / 'results/scored-g1/results.json'
result = json.loads(RESULT.read_bytes())
checks = rows_checked = 0
maximum_error = 0.0
panels = {}


def equal(actual, expected):
    global checks, maximum_error
    checks += 1
    if actual is None or expected is None:
        assert actual is expected, (actual, expected)
        return
    error = abs(actual-expected)
    maximum_error = max(maximum_error, error)
    assert error <= 1e-12*max(1, abs(expected)), (actual, expected)


for case in result['cases']:
    folder = 'replays-g2' if case['branch'] == 'reconstructed' else 'replays-g1'
    path = ROOT / 'results' / folder / (case['name']+'.jsonl')
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == case['source_sha256']
    rows = [json.loads(line) for line in raw.splitlines()]
    assert [row['hours'] for row in rows] == list(range(1, int(case['duration_h'])+1))
    rebuilt = {}
    previous = {name: 0 for name in ('ever_exited', 'ever_returned', 'exit_crossings', 'return_crossings')}
    for row in rows:
        rows_checked += 1
        release = row['released']
        gate, bay, coast = row['golden_gate'], *row['meshes']
        fate = math.fsum(row[key] for key in ('in_water','canal_in_water','canal_exported',
            'network_to_sea','mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join'))
        equal(fate, release)
        equal(row['accounted'], fate)
        equal(row['in_water'] + row['canal_in_water'], math.fsum(item['in_water'] for item in [*row['networks'],*row['meshes']]))
        assert row['lost_at_join'] == row['unsupported_at_join'] == 0
        assert 0 <= gate['ever_returned'] <= gate['ever_exited'] <= release
        assert gate['return_crossings'] <= gate['exit_crossings']
        for name in previous:
            assert gate[name] >= previous[name]
            previous[name] = gate[name]
        outside = bay['in_water'] - bay['inside_mouth'] + coast['in_water']
        metrics = {'current_outside_gate':outside/release,
            'outside_or_exited_model':(outside+row['mesh_to_sea'])/release,
            'ever_exited':gate['ever_exited']/release,'ever_returned':gate['ever_returned']/release,
            'coast_current':coast['in_water']/release,'outer_model_loss':row['mesh_to_sea']/release,
            'coast_entry_gross_mass':coast['released'],'coast_return_gross_mass':coast['handed_on'],
            'suisun_carquinez_current':gate['now_suisun_carquinez']/release,
            'suisun_carquinez_ever':gate['ever_suisun_carquinez']/release,
            'san_pablo_current':gate['now_san_pablo']/release,'delta_current':row['networks'][0]['in_water']/release,
            'lost_at_join':row['lost_at_join'],'unsupported_at_join':row['unsupported_at_join'],
            'diverted':row['diverted']/release,'accounted_mass_error':fate-release}
        assert all(math.isfinite(value) for value in metrics.values())
        rebuilt[row['hours']] = metrics
    equal(case['first_gate_exit_h'], next((row['hours'] for row in rows if row['golden_gate']['ever_exited']>0),None))
    equal(case['first_coast_entry_h'], next((row['hours'] for row in rows if row['meshes'][1]['released']>0),None))
    for hour, values in case['panels'].items():
        for name, expected in values.items():
            equal(rebuilt[float(hour)][name], expected)
    key = tuple(case[name] for name in ('site','phase_hour','mode','seed','branch'))
    assert key not in panels
    panels[key] = rebuilt

for pair in result['paired']:
    key = tuple(pair[name] for name in ('site','phase_hour','mode','seed'))
    for label, left, right in [('repair_minus_symmetric_control','repaired','reconstructed'),
                              ('symmetric_control_minus_archive','reconstructed','archived')]:
        for hour, values in pair[label].items():
            for name, expected in values.items():
                equal(panels[(*key,left)][float(hour)][name]-panels[(*key,right)][float(hour)][name], expected)

for site, modes in result['summary'].items():
    for mode, groups in modes.items():
        for branch in ('archived','reconstructed','repaired'):
            for hour, metrics in groups[branch].items():
                selected=[v[float(hour)] for k,v in panels.items() if k[0]==site and k[2]==mode and k[4]==branch]
                for name, expected in metrics.items():
                    values=[v[name] for v in selected]
                    for statistic, actual in {'mean':statistics.fmean(values),'min':min(values),'max':max(values)}.items():
                        equal(actual, expected[statistic])
        for name, expected in groups['paired_day7'].items():
            values=[v[168][name]-panels[(*key[:4],'reconstructed')][168][name]
                    for key,v in panels.items() if key[0]==site and key[2]==mode and key[4]=='repaired']
            for statistic, actual in {'mean':statistics.fmean(values),'min':min(values),'max':max(values),
                'positive':sum(v>0 for v in values),'negative':sum(v<0 for v in values),'zero':sum(v==0 for v in values)}.items():
                equal(actual, expected[statistic])

print(json.dumps({'passed':True,'selected_cases':len(panels),'rows_checked':rows_checked,
    'scalar_checks':checks,'maximum_error':maximum_error,
    'score_sha256':hashlib.sha256(RESULT.read_bytes()).hexdigest(),
    'all_fate_and_water_totals_closed':True,
    'day7_repair_outside_differences':[pair['repair_minus_symmetric_control']['168']['current_outside_gate'] for pair in result['paired']],
    'interpretation':'Only saved replay arithmetic audited; no environmental validation or permanent-export inference.'}))
