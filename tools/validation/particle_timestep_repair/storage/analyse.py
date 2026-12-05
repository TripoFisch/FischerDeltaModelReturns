"""Verify archived bytes and compare every pre-existing river benchmark case."""
import hashlib
import json
import math
from pathlib import Path
import sys


def analyse(evidence):
    def read(name):
        return json.loads((evidence / name).read_text())

    manifest = read('manifest.json')
    for name, expected in manifest.items():
        data = (evidence / name).read_bytes()
        assert len(data) == expected['bytes'], name
        assert hashlib.sha256(data).hexdigest() == expected['sha256'], name
    execution = read('river-execution.json')
    assert execution['success'] and len(execution['runs']) == 4
    baseline, fixed = execution['builds']
    assert baseline['phase'] == 'baseline2' and fixed['phase'] == 'fixed'
    assert baseline['native']['sha256'] != fixed['native']['sha256']
    assert baseline['native_behavior']['returncode'] == fixed['native_behavior']['returncode'] == 0
    differences = sorted(name for name, value in baseline['source_sha256'].items()
                         if fixed['source_sha256'].get(name) != value)
    assert set(baseline['source_sha256']) == set(fixed['source_sha256'])
    assert differences == ['crates/fdmr-math/src/parcel.rs',
                           'crates/fdmr-math/src/tidal_storage.rs',
                           'python/tests/test_parcel_binding.py']
    for benchmark in ('rhine_dye', 'maryland_dye'):
        old = read('baseline2-' + benchmark + '-execution.json')
        new = read('fixed-' + benchmark + '-execution.json')
        assert old['inputs_sha256'] == new['inputs_sha256']
        assert old['returncode'] == new['returncode'] == 0
        assert old['original_result_sha256'] == old['result_sha256']
        assert old['original_result_sha256'] == new['original_result_sha256']
    old = read('baseline2-rhine_dye-results.json')['reaches']
    new = read('fixed-rhine_dye-results.json')['reaches']
    rhine = []
    for name, rows in old.items():
        assert rows[:2] == new[name][:2], 'measured or no-storage Rhine output changed'
        a, b = rows[2], new[name][2]
        rhine.append({'reach': name, 'old': a, 'fixed': b,
                      'shape_rmse_change': b['shape_rmse_per_d'] - a['shape_rmse_per_d'],
                      'centroid_error_old_d': abs(a['centroid_d'] - rows[0]['centroid_d']),
                      'centroid_error_fixed_d': abs(b['centroid_d'] - rows[0]['centroid_d'])})
    old = read('baseline2-maryland_dye-results.json')
    new = read('fixed-maryland_dye-results.json')
    assert old['betas'] == new['betas']
    maryland = []
    for name, stream in old['streams'].items():
        current = new['streams'][name]
        assert stream['no_storage_by_law'] == current['no_storage_by_law']
        for a, b in zip(stream['folds'], current['folds']):
            assert a['held_out'] == b['held_out'] and a['fitted_on'] == b['fitted_on']
            held = str(a['held_out'])
            fixed_at_old_beta = current['mean_rel_shape_rmse_by_beta'][held][old['betas'].index(a['beta'])]
            old_score = a['held_out_rel_shape_rmse']['fitted beta']
            new_score = b['held_out_rel_shape_rmse']['fitted beta']
            maryland.append({'stream': name, 'held_out': a['held_out'],
                             'old_beta': a['beta'], 'fixed_refitted_beta': b['beta'],
                             'old_score': old_score, 'fixed_at_old_beta': fixed_at_old_beta,
                             'fixed_refitted_score': new_score,
                             'unchanged_no_storage_score': a['held_out_rel_shape_rmse']['no storage'],
                             'change_at_old_beta': fixed_at_old_beta - old_score,
                             'change_after_refit': new_score - old_score})
    def directions(key):
        values = [r[key] for r in maryland]
        return {'better': sum(v < 0 for v in values), 'worse': sum(v > 0 for v in values),
                'unchanged': sum(v == 0 for v in values), 'mean_change': sum(values) / len(values)}
    # Independent closed-form budgets, separate from sampled regression results.
    uptake = [{'dt_s': step, 'old_capture_probability_after_100s': 1 - (1 - 0.01 * step) ** (100 / step),
               'exact_capture_probability_after_100s': -math.expm1(-1.0)} for step in (100, 25, 5)]
    beta, rate, total = 0.25, 1e-5, 100_000.0
    dead_zone = []
    for steps in (1, 4, 20):
        dt = total / steps
        pin, pout = -math.expm1(-rate * dt), -math.expm1(-rate / beta * dt)
        equilibrium = pin / (pin + pout)
        for initial in (0.0, 1.0):
            old_probability = equilibrium + (initial - equilibrium) * (1 - pin - pout) ** steps
            exact = beta / (1 + beta) + (initial - beta / (1 + beta)) * math.exp(-rate * (1 + 1 / beta) * total)
            dead_zone.append({'steps': steps, 'initial_stored_share': initial,
                              'old_end_stored_probability': old_probability, 'exact_end_stored_probability': exact})
    return {'byte_checks': len(manifest), 'only_changed_build_sources': differences,
            'native_behavior': {phase: read(phase + '-native-behavior.log') for phase in ('baseline2', 'fixed')},
            'rhine': rhine, 'maryland': maryland,
            'maryland_at_fixed_old_beta': directions('change_at_old_beta'),
            'maryland_refitted': directions('change_after_refit'),
            'analytic_fixed_volume_uptake': uptake, 'analytic_two_state_storage': dead_zone,
            'limitations': ['The river benchmark dates and random seeds are reused development evidence.',
                            'Same seeds do not keep stochastic paths paired after transition decisions change.',
                            'Maryland uses dye-derived velocities; this is a shape comparison, not independent travel-time validation.',
                            'Exact state probabilities do not give exact within-step residence or moving time.',
                            'Shrinking marsh drainage remains linear in lost volume and is not replaced by a constant-volume hazard.',
                            'This fixes storage probability laws, not the unresolved Richmond trajectory mechanism.']}


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('evidence')
    result = analyse(folder)
    target = folder / 'comparison.json'
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({'rhine': result['rhine'], 'maryland_at_fixed_old_beta': result['maryland_at_fixed_old_beta'],
                      'maryland_refitted': result['maryland_refitted']}))
