"""Measured-stage tangent storage, on shared flux coverage; never fitted residuals."""
from __future__ import annotations

import importlib.util
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('storage_bypass', HERE.parent / 'river_operations/bypass.py')
bypass = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bypass
spec.loader.exec_module(bypass)
ledger = bypass.ledger
SITES = ('11390500', '11425500', '11447650')
REACHES = ('wilkins_verona', 'verona_freeport')


def stage_series(rows, site, source, start, end):
    """Keep flagged/conflicting knots invalid; require the declared gauge sensor."""
    values, flags, statuses = {}, Counter(), Counter()
    invalid, conflicts = 0, set()
    for row in rows:
        if (row.get('monitoring_location_id') != 'USGS-' + site
                or row.get('parameter_code') != source['parameter_code']
                or row.get('time_series_id') != source['time_series_id']
                or row.get('statistic_id') != '00011'
                or row.get('unit_of_measure') != 'ft'):
            raise ValueError('Unexpected USGS stage identity/units/statistic')
        t = bypass.epoch(row['time'])
        if not start <= t <= end:
            continue
        flag = row.get('qualifier')
        flags[str(flag)] += 1
        statuses[str(row.get('approval_status'))] += 1
        try:
            h = float(row.get('value'))
        except (ValueError, TypeError):
            h = np.nan
        if not (flag is None or flag == [] or isinstance(flag, str) and not flag.strip()) or not np.isfinite(h):
            h = np.nan
            invalid += 1
        else:
            h *= .3048
        if t in values and not (values[t] == h or np.isnan(values[t]) and np.isnan(h)):
            conflicts.add(t)
        values[t] = h
    for t in conflicts:
        values[t] = np.nan
    times = np.array(sorted(values), dtype=float)
    heights = np.array([values[t] for t in times])
    if not len(times):
        times, heights = np.array([start, end]), np.array([np.nan, np.nan])
    finite = heights[np.isfinite(heights)]
    return ledger.Series(times, heights, 1350.), {
        'site': site, 'parameter_code': source['parameter_code'], 'time_series_id': source['time_series_id'],
        'datum': source.get('datum'), 'rows': sum(flags.values()), 'invalid_rows': invalid,
        'conflicting_duplicate_times': len(conflicts), 'flags': dict(flags), 'approval_status': dict(statuses),
        'finite_rows': len(finite), 'native_median_spacing_s': float(np.median(np.diff(times))) if len(times) > 1 else None,
        'minimum_m': float(finite.min()) if len(finite) else None,
        'maximum_m': float(finite.max()) if len(finite) else None, 'max_interpolation_gap_s': 1350.}


def tangent_storage(length_m, upstream_width_m, downstream_width_m, upstream_change_m, downstream_change_m):
    """Exact integral of linear width times linear temporal stage change."""
    if not np.isfinite([length_m, upstream_width_m, downstream_width_m]).all() or min(
            length_m, upstream_width_m, downstream_width_m) <= 0:
        raise ValueError('Positive finite length and widths required')
    du, dd = np.asarray(upstream_change_m), np.asarray(downstream_change_m)
    if du.shape != dd.shape or not np.isfinite(du).all() or not np.isfinite(dd).all():
        raise ValueError('Matching finite stage changes required')
    return length_m / 6 * ((2 * upstream_width_m + downstream_width_m) * du
                         + (upstream_width_m + 2 * downstream_width_m) * dd)


def shared_intervals(prior_intervals, flows, stages):
    """Refine previous covered intervals, never bridge an invalid internal knot."""
    prior = np.asarray(prior_intervals, dtype=float).reshape(-1, 2)
    if not len(prior):
        return np.empty((0, 2)), {}, {}
    if not np.isfinite(prior).all() or np.any(prior[:, 1] <= prior[:, 0]) or np.any(prior[1:, 0] < prior[:-1, 1]):
        raise ValueError('Ordered disjoint increasing prior intervals required')
    sources = [*flows.values(), *stages.values()]
    knots = np.unique(np.concatenate([prior.ravel(), *[s.times[
        (s.times > prior[0, 0]) & (s.times < prior[-1, 1])] for s in sources]]))
    middle = (knots[:-1] + knots[1:]) * .5
    index = np.searchsorted(prior[:, 0], middle, side='right') - 1
    good = (index >= 0) & (middle < prior[np.maximum(index, 0), 1])
    good &= np.diff(knots) <= min(s.max_gap_s for s in sources)
    fs = {name: ledger.sample(s, knots) for name, s in flows.items()}
    hs = {name: ledger.sample(s, knots) for name, s in stages.items()}
    for v in [*fs.values(), *hs.values()]:
        good &= np.isfinite(v[:-1]) & np.isfinite(v[1:])
    endpoints = np.stack([knots[:-1][good], knots[1:][good]], axis=-1)
    return endpoints, {k: np.stack([v[:-1][good], v[1:][good]], axis=-1) for k, v in fs.items()}, {
        k: np.stack([v[:-1][good], v[1:][good]], axis=-1) for k, v in hs.items()}


def residuals(volumes):
    a, b, c, d, e, f = bypass.NAMES
    up = volumes[a] + volumes[b] + volumes[c] - volumes[d]
    down = volumes[d] + volumes[e] - volumes[f]
    expanded = up + volumes['CDR'] - volumes['RCS'] - volumes['FWB']
    return {'original': {'wilkins_verona': up, 'verona_freeport': down, 'wilkins_freeport': up + down},
            'expanded': {'wilkins_verona': expanded, 'verona_freeport': down,
                         'wilkins_freeport': expanded + down}}


def analyze(prior_intervals, flows, stages, widths, lengths):
    intervals, qs, hs = shared_intervals(prior_intervals, flows, stages)
    seconds = float(np.diff(intervals, axis=1).sum())
    if not seconds:
        return {'status': 'no_common_support', 'covered_hours': 0, 'cases': {}}
    dt = intervals[:, 1] - intervals[:, 0]
    volumes = {k: float(np.sum(v.mean(axis=1) * dt)) for k, v in qs.items()}
    residual = residuals(volumes)
    dh = {k: np.diff(v, axis=1).ravel() for k, v in hs.items()}
    cases = {}
    for case, w in {'zero_storage': None, **widths}.items():
        terms = {reach: (tangent_storage(lengths[reach], w[SITES[i]], w[SITES[i + 1]],
                                         dh[SITES[i]], dh[SITES[i + 1]]) if w else np.zeros(len(dt)))
                 for i, reach in enumerate(REACHES)}
        terms['wilkins_freeport'] = terms[REACHES[0]] + terms[REACHES[1]]
        changes = {k: float(v.sum()) for k, v in terms.items()}
        corrected = {kind: {k: v - changes[k] for k, v in row.items()} for kind, row in residual.items()}
        exterior = (volumes[SITES[0]] + volumes['feather_below_yuba'] + volumes['bear']
                    + volumes['american'] - volumes[SITES[2]] + volumes['CDR'] - volumes['RCS']
                    - volumes['FWB'] - changes['wilkins_freeport'])
        cases[case] = {'widths_m': w, 'storage_change_m3': changes,
            'storage_mean_m3s': {k: v / seconds for k, v in changes.items()},
            'gross_storage_gain_m3': {k: float(np.maximum(v, 0).sum()) for k, v in terms.items()},
            'gross_storage_release_m3': {k: float(np.minimum(v, 0).sum()) for k, v in terms.items()},
            'unresolved_residual_m3': corrected,
            'unresolved_mean_m3s': {kind: {k: v / seconds for k, v in row.items()} for kind, row in corrected.items()},
            'absolute_mean_residual_reduction_m3s': {kind: {k: (abs(residual[kind][k]) - abs(v)) / seconds
                for k, v in row.items()} for kind, row in corrected.items()},
            'internal_boundary_cancellation_error_m3': corrected['expanded'][REACHES[0]]
                + corrected['expanded'][REACHES[1]] - exterior}
    return {'status': 'unresolved_budget', 'covered_hours': seconds / 3600,
        'covered_intervals_utc_seconds': intervals.tolist(),
        'continuous_blocks': int(1 + np.sum(intervals[1:, 0] != intervals[:-1, 1])),
        'boundary_volume_m3': volumes, 'flux_residual_before_storage_m3': residual,
        'covered_stage_changes_m': {k: {'signed_sum': float(v.sum()), 'absolute_sum': float(np.abs(v).sum()),
            'maximum_absolute_interval': float(np.abs(v).max())} for k, v in dh.items()},
        'covered_stage_ranges_m': {k: [float(v.min()), float(v.max())] for k, v in hs.items()},
        'covered_flow_ranges_m3s': {k: [float(v.min()), float(v.max())] for k, v in qs.items()}, 'cases': cases}
