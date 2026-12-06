"""Independent scalar audit of every partition/group/lead and missing window."""
import hashlib
import math

import numpy as np

from followup_common import NAMES, VERSIONS


def audit(result, older, newer, data, extra, verify_harms):
    times, sites = data['times'].tolist(), data['station_sites'].tolist()
    origin = older['receipt']['origin']
    groups = ['all', 'western', 'interior', *['station:' + site for site in sites]]
    leads = ['all', 'days1-3', 'days4-7', 'days8-14', *['day:' + str(day) for day in range(1, 15)]]
    checks, maximum, panel_count, harm_count = 0, 0.0, 0, 0
    ties = []

    def close(a, b):
        nonlocal checks, maximum
        assert math.isfinite(float(a)) and math.isfinite(float(b))
        difference = abs(float(a) - float(b))
        assert difference < 1e-9, (a, b)
        maximum = max(maximum, difference)
        checks += 1

    for version in VERSIONS:
        predictions = {name: data[name] for name in NAMES}
        if version == VERSIONS[1]:
            predictions.update({name: extra[name] for name in NAMES[3:]})
        old = {(i, j) for i in range(len(times)) for j in range(len(sites)) if older['support'][version][i, j]}
        new = {(i, j) for i in range(len(times)) for j in range(len(sites)) if newer['support'][version][i, j]}
        previous_sites = {j for _, j in old}
        added = new - old
        partitions = {'old_full': old, 'new_full': new, 'fixed_intersection': old & new,
                      'lost': old - new, 'additions': added, 'fixed_intersection_old_observations': old & new}
        for sk in ('previous_sites', 'new_sites'):
            for tk in ('already_elapsed', 'newly_elapsed'):
                partitions[sk + ':' + tk] = {(i, j) for i, j in added
                    if (j in previous_sites) == (sk == 'previous_sites')
                    and (times[i] <= older['receipt']['cutoff']) == (tk == 'already_elapsed')}
        assert set(result['versions'][version]) == set(partitions)
        for partition, members in partitions.items():
            record = result['versions'][version][partition]
            score = record['score']
            source = older if partition in ('old_full', 'lost', 'fixed_intersection_old_observations') else newer
            assert record['cutoff'] == source['receipt']['cutoff']
            assert record['observation_vintage'] == ('older' if source is older else 'newer')
            assert score['common_pairs'] == len(members)
            mask = np.zeros((len(times), len(sites)), dtype='u1')
            for i, j in members:
                mask[i, j] = 1
            assert score['common_mask_sha256'] == hashlib.sha256(mask.tobytes()).hexdigest()
            assert score['pending_targets'] == sum(t > record['cutoff'] for t in times)
            rows = score['panels']
            assert len(rows) == len(groups) * len(leads)
            assert [(row['group'], row['lead']) for row in rows] == [(group, lead) for group in groups for lead in leads]
            decisions = []
            for row in rows:
                group, lead = row['group'], row['lead']

                def selected(i, j):
                    region = group == 'all' or (group == 'western' and sites[j] in ('PCT', 'CSE', 'EMM')) or (group == 'interior' and sites[j] not in ('PCT', 'CSE', 'EMM')) or group == 'station:' + sites[j]
                    delta = times[i] - origin
                    period = lead == 'all' or (lead == 'days1-3' and 0 < delta <= 3 * 86400) or (lead == 'days4-7' and 3 * 86400 < delta <= 7 * 86400) or (lead == 'days8-14' and 7 * 86400 < delta <= 14 * 86400)
                    if lead.startswith('day:'):
                        day = int(lead.split(':')[1])
                        period = (day - 1) * 86400 < delta <= day * 86400
                    return region and period

                cells = sorted((i, j) for i, j in members if selected(i, j))
                assert row['pairs'] == len(cells)
                assert row['status'] == ('scored' if cells else 'no_common_elapsed_support')
                panel_count += 1
                checks += 1
                independent = {}
                for name in NAMES if cells else ():
                    errors = [float(predictions[name][i, j]) - float(source['support']['observed'][i, j]) for i, j in cells]
                    independent[name] = {'n': len(cells), 'mae': math.fsum(map(abs, errors)) / len(cells),
                                         'rmse': math.sqrt(math.fsum(e * e for e in errors) / len(cells)),
                                         'bias': math.fsum(errors) / len(cells)}
                    for metric, value in independent[name].items():
                        close(value, row['scores'][name][metric])
                assert set(row['scores']) == set(independent)
                for name in independent:
                    for control in (*NAMES[3:], 'free'):
                        if name != control:
                            decisions.append((group, lead, name, control,
                                              independent[name]['mae'] - independent[control]['mae'],
                                              row['scores'][name]['mae'] - row['scores'][control]['mae']))
            current_ties = verify_harms(decisions, score['harms'])
            ties.extend([dict(item, version=version, partition=partition) for item in current_ties])
            harm_count += len(score['harms'])
            # No full day is eligible in this explicitly bounded first-day prefix.
            assert max(times[i] for i, _ in members) - origin < 12 * 3600 if members else True
            assert score['daily_means'] == []
    return {'passed': True, 'scalar_checks': checks, 'panels': panel_count, 'harms_checked': harm_count,
            'maximum_metric_difference': maximum, 'numerical_decision_ties': ties}


def audit_missing(result, capture, times, sites):
    def expand(windows):
        selected = []
        for window in windows:
            items = [int(t) for t in times if window['first'] <= t <= window['last']]
            assert len(items) == window['targets'] and items
            assert items == list(range(window['first'], window['last'] + 1, 900))
            selected.extend(items)
        assert len(selected) == len(set(selected))
        return set(selected)

    cutoff, origin = capture['receipt']['cutoff'], capture['receipt']['origin']
    elapsed = {int(t) for t in times if origin < t <= cutoff}
    future = {int(t) for t in times if t > cutoff}
    assert result['cutoff'] == cutoff and result['elapsed_target_times'] == len(elapsed)
    assert result['future_target_times'] == len(future) and expand(result['future_windows']) == future
    checks = 4
    assert set(result['stations']) == set(sites)
    for j, site in enumerate(sites):
        row = result['stations'][site]
        observed = {int(t) for i, t in enumerate(times) if math.isfinite(float(capture['support']['observed'][i, j])) and t in elapsed}
        assert row['accepted_observations'] == len(observed)
        assert expand(row['missing_accepted_observation_windows']) == elapsed - observed
        checks += 2
        for version in VERSIONS:
            common = {int(t) for i, t in enumerate(times) if capture['support'][version][i, j]}
            cohort = row['cohorts'][version]
            assert cohort['common_pairs'] == len(common)
            assert expand(cohort['missing_common_windows']) == elapsed - common
            assert expand(cohort['accepted_but_prediction_or_baseline_unavailable_windows']) == observed - common
            checks += 3
    return {'passed': True, 'scalar_checks': checks}
