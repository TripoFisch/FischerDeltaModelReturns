"""All frozen lead/group panels on each exact arrival-support partition."""
import numpy as np

from followup_common import NAMES, VERSIONS


def build(older, newer, data, extra, compare, methods):
    times, sites = data['times'], data['station_sites'].tolist()
    result = {}
    for version in VERSIONS:
        predictions = {name: data[name] for name in NAMES}
        if version == VERSIONS[1]:
            predictions.update({name: extra[name] for name in NAMES[3:]})
        partitions = compare.masks(older['support'][version], newer['support'][version], times, older['receipt']['cutoff'])
        partitions['fixed_intersection_old_observations'] = partitions['fixed_intersection']
        records = {}
        for name, mask in partitions.items():
            source = older if name in ('old_full', 'lost', 'fixed_intersection_old_observations') else newer
            observed = np.where(mask, source['support']['observed'], np.nan)
            score, actual_mask = methods.score(times, observed, predictions, sites, source['receipt']['origin'], source['receipt']['cutoff'])
            if not np.array_equal(mask, actual_mask):
                raise ValueError('partition scoring changed exact support')
            records[name] = {'observation_vintage': 'older' if source is older else 'newer',
                             'cutoff': source['receipt']['cutoff'], 'score': score}
        result[version] = records
    return {'classification': 'All original site/region/lead panels on fixed, revised, lost and added support; no new predictions',
            'versions': result}


def windows(times, selected):
    indexes = np.flatnonzero(selected)
    groups = []
    for index in indexes:
        if not groups or index != groups[-1][-1] + 1:
            groups.append([])
        groups[-1].append(int(index))
    return [{'first': int(times[group[0]]), 'last': int(times[group[-1]]), 'targets': len(group)} for group in groups]


def missing(capture, times, sites):
    elapsed = (times > capture['receipt']['origin']) & (times <= capture['receipt']['cutoff'])
    observed = capture['support']['observed']
    result = {'cutoff': capture['receipt']['cutoff'], 'elapsed_target_times': int(elapsed.sum()),
              'future_target_times': int((times > capture['receipt']['cutoff']).sum()),
              'future_windows': windows(times, times > capture['receipt']['cutoff']), 'stations': {}}
    for j, site in enumerate(sites):
        accepted = np.isfinite(observed[:, j])
        result['stations'][site] = {
            'accepted_observations': int((accepted & elapsed).sum()),
            'missing_accepted_observation_windows': windows(times, elapsed & ~accepted),
            'cohorts': {version: {
                'common_pairs': int(capture['support'][version][:, j].sum()),
                'missing_common_windows': windows(times, elapsed & ~capture['support'][version][:, j]),
                'accepted_but_prediction_or_baseline_unavailable_windows': windows(times, elapsed & accepted & ~capture['support'][version][:, j])}
                for version in VERSIONS}}
    return result
