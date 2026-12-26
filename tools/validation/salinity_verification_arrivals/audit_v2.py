"""Independent scalar reconstruction from provider rows and frozen arrays; read-only."""
import argparse
import ast
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from full_audit_v2 import verify_harms

NAMES = ('free', 'once_initialized', 'native_cadence', 'persistence', 'previous_24h_repeat', 'preceding_25h_mean')


def audit(root, frozen, plan_path=None, comparison_path=None):
    plan = json.loads((plan_path or root / 'plan.json').read_text())
    result = json.loads((comparison_path or root / 'evidence/results-t03-t04/comparison.json').read_text())
    with np.load(frozen / 'prospective-results-s5/retrospective.npz', allow_pickle=False) as archive:
        trace = {k: archive[k] for k in (*NAMES, 'times', 'station_sites')}
    with np.load(frozen / 'baseline-primary-s6/baselines.npz', allow_pickle=False) as archive:
        extra = {k: archive[k] for k in NAMES[3:]}
    times, sites = trace['times'].tolist(), trace['station_sites'].tolist()
    ti, si = {t: i for i, t in enumerate(times)}, {s: j for j, s in enumerate(sites)}
    observed, receipts = [], []
    checked_files = 0
    for key in ('older', 'newer'):
        folder = root / 'evidence/inputs' / plan[key + '_capture']
        complete = json.loads((folder / 'complete.json').read_text())
        assert hashlib.sha256((folder / 'complete.json').read_bytes()).hexdigest() == plan[key + '_complete_sha256']
        attempt = folder / complete['attempt']
        for name, digest in complete['manifest'].items():
            assert hashlib.sha256((attempt / name).read_bytes()).hexdigest() == digest
            checked_files += 1
        receipt = json.loads((attempt / 'receipt.json').read_text())
        receipts.append(receipt)
        raw = json.loads((attempt / 'raw.json').read_text())
        grouped = {}
        for row in raw:
            assert row['stationId'] in sites and row['SENSOR_NUM'] == 100 and row['durCode'] == 'E'
            assert row['units'].strip().upper() == 'US/CM'
            t = int((datetime.strptime(row['date'], '%Y-%m-%d %H:%M') + timedelta(hours=8)).replace(tzinfo=timezone.utc).timestamp())
            assert receipt['origin'] <= t <= receipt['cutoff'] <= receipt['received_at']
            grouped.setdefault((row['stationId'], t), []).append(row)
        values = {}
        for cell, rows in grouped.items():
            signatures = {(str(r['value']), r.get('dataFlag'), r.get('obsDate')) for r in rows}
            if len(signatures) != 1 or cell[1] not in ti:
                continue
            row = rows[0]
            try:
                value = float(row['value'])
            except (ValueError, TypeError):
                continue
            if not str(row.get('dataFlag') or '').strip() and math.isfinite(value) and 0 <= value <= 60000:
                values[cell] = value
        observed.append(values)
    checks, maximum, panels_checked, harm_checks = 0, 0., 0, 0
    def close(a, b):
        nonlocal checks, maximum
        difference = abs(float(a) - float(b))
        maximum = max(maximum, difference)
        checks += 1
        assert difference < 1e-9, (a, b)
    summaries = {}
    numerical_ties = []
    for version, actual in result['versions'].items():
        predictions = {k: trace[k] for k in NAMES}
        if version == 'supplemental_preorigin_primary_s6':
            predictions.update(extra)
        def predictor(name, cell):
            return float(predictions[name][ti[cell[1]], si[cell[0]]])
        supports = [{cell for cell in ob if all(math.isfinite(predictor(name, cell)) and predictor(name, cell) >= 0 for name in NAMES)} for ob in observed]
        old, new = supports
        kept, lost, added = old & new, old - new, new - old
        existing_sites = {cell[0] for cell in old}
        sets = {'old_full': old, 'new_full': new, 'fixed_intersection': kept, 'lost': lost, 'additions': added,
                'fixed_intersection_old_observations': kept}
        for site_kind in ('previous_sites', 'new_sites'):
            for time_kind in ('already_elapsed', 'newly_elapsed'):
                sets[site_kind + ':' + time_kind] = {cell for cell in added
                    if (cell[0] in existing_sites) == (site_kind == 'previous_sites')
                    and (cell[1] <= receipts[0]['cutoff']) == (time_kind == 'already_elapsed')}
        assert {(r['site'], r['t']) for r in actual['cells']} == old | new
        for cell in actual['cells']:
            key = cell['site'], cell['t']
            assert key in sets[cell['partition']]
            assert cell['older_observation'] == observed[0].get(key)
            assert cell['newer_observation'] == observed[1].get(key)
            for name in NAMES:
                close(cell['predictions'][name], predictor(name, key))
        for partition, regions in actual['panels'].items():
            vintage = observed[0] if partition in ('old_full', 'lost', 'fixed_intersection_old_observations') else observed[1]
            for region, panel in regions.items():
                selected = {cell for cell in sets[partition] if region == 'all'
                    or (region == 'western' and cell[0] in ('PCT', 'CSE', 'EMM'))
                    or (region == 'interior' and cell[0] not in ('PCT', 'CSE', 'EMM'))
                    or region == 'station:' + cell[0]}
                assert len(selected) == panel['pairs']
                mask = np.zeros((len(times), len(sites)), dtype='u1')
                for site, stamp in selected:
                    mask[ti[stamp], si[site]] = 1
                assert hashlib.sha256(mask.tobytes()).hexdigest() == panel['mask_sha256']
                panels_checked += 1
                scores = {}
                for name in NAMES if selected else ():
                    errors = [predictor(name, cell) - vintage[cell] for cell in sorted(selected)]
                    absolute = math.fsum(abs(e) for e in errors)
                    scores[name] = {'n': len(errors), 'mae': absolute / len(errors), 'bias': math.fsum(errors) / len(errors),
                        'rmse': math.sqrt(math.fsum(e*e for e in errors) / len(errors)), 'absolute_error_sum': absolute}
                    for metric, value in scores[name].items():
                        close(value, panel['scores'][name][metric])
                decisions = [(region, partition, name, control,
                              scores[name]['mae'] - scores[control]['mae'],
                              panel['scores'][name]['mae'] - panel['scores'][control]['mae'])
                             for name in scores for control in (*NAMES[3:], 'free') if name != control]
                ties = verify_harms(decisions, [dict(h, group=region, lead=partition) for h in panel['harms']])
                numerical_ties.extend([dict(t, version=version) for t in ties])
                for h in panel['harms']:
                    close(h['mae_increase'], scores[h['branch']]['mae'] - scores[h['control']]['mae'])
                    harm_checks += 1
        def mae(name, keys, vintage):
            return math.fsum(abs(predictor(name, cell) - observed[vintage][cell]) for cell in sorted(keys)) / len(keys)
        for name, attribution in actual['mae_change_attribution'].items():
            a, b, c, d = mae(name, old, 0), mae(name, kept, 0), mae(name, kept, 1), mae(name, new, 1)
            for key, value in {'old_mae': a, 'new_mae': d, 'total_change': d-a, 'support_loss_effect': b-a,
                               'accepted_value_revision_effect': c-b, 'support_expansion_effect': d-c}.items():
                close(value, attribution[key])
        revisions = sum(observed[0][cell] != observed[1][cell] for cell in kept)
        assert revisions == actual['accepted_value_revisions_on_intersection']
        summaries[version] = {'old': len(old), 'new': len(new), 'kept': len(kept), 'lost': len(lost), 'added': len(added), 'revised_accepted': revisions}
    # The operational version change only hardens output identity; QA parsing is identical.
    old_source = root.parent / 'salinity_live_verification/evidence/executed-source-v1/verify.py'
    new_source = root / 'evidence/installed-source/verify.py.txt'
    def function(source, name):
        tree = ast.parse(source.read_text())
        return ast.dump(next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name), include_attributes=False)
    assert function(old_source, 'normalize') == function(new_source, 'normalize')
    assert hashlib.sha256(new_source.read_bytes()).hexdigest() == plan['installed_source_sha256']
    return {'passed': True, 'scalar_checks': checks, 'panels': panels_checked, 'harm_checks': harm_checks,
            'capture_member_hashes': checked_files, 'max_absolute_difference': maximum, 'versions': summaries,
            'numerical_decision_ties': numerical_ties, 'normalization_ast_unchanged': True, 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).parent)
    parser.add_argument('--frozen', type=Path, required=True)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--plan', type=Path)
    parser.add_argument('--comparison', type=Path)
    args = parser.parse_args()
    result = audit(args.root, args.frozen, args.plan, args.comparison)
    if args.receipt:
        with args.receipt.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result))
