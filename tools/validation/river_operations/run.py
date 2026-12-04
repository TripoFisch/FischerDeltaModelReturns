"""Independent release-pulse routing audit using immutable observed forcing.

This is a perfect-operations hindcast, not an as-issued weather/operations
forecast. Future main-stem observations enter only reconstruction and scoring.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import numpy as np

DAY = 86400
STEP = 900


def stamp(text):
    return int(datetime.fromisoformat(text).timestamp())


def read(path, source, site, parameter='discharge'):
    with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True) as db:
        rows = db.execute('SELECT o.t,o.value FROM obs o JOIN series s ON s.id=o.series_id '
            'WHERE s.source=? AND s.site=? AND s.parameter=? AND o.value IS NOT NULL ORDER BY o.t',
            (source, site, parameter)).fetchall()
    if not rows:
        raise ValueError(f'no observations for {source}:{site}:{parameter}')
    t, q = np.asarray(rows, dtype=float).T
    return t, q


def baseline(times, values, origin, days=3):
    good = (times >= origin - days * DAY) & (times < origin) & np.isfinite(values)
    if good.sum() < days * 24:
        raise ValueError('insufficient pre-origin baseline observations')
    return float(np.mean(values[good]))


def event_timing(times, values, base, max_interval, bounds=None):
    """Identify a complete crest and its first half-excess recession crossing.

    A contiguous equal-maximum plateau is timed at its midpoint. Flat series,
    multiple separated equal crests, missing window support, and crests touching
    a boundary have no identified event time. A gap anywhere in the search
    window could hide a different crest, so timing is conservatively censored.
    Recession uses half this series' own peak excess above the common baseline,
    with linear interpolation only across an observed post-plateau interval.
    """
    t, y = np.asarray(times, dtype=float), np.asarray(values, dtype=float)
    result = {'peak_at': None, 'peak_status': 'insufficient_samples',
              'recession_half_at': None, 'recession_half_m3s': None,
              'recession_half_status': 'peak_unidentified'}
    if not len(t):
        return result
    if np.allclose(y, y[0], rtol=1e-12, atol=1e-12):
        result['peak_status'] = 'flat'
        return result
    if len(t) < 3:
        return result
    if np.any(np.diff(t) > max_interval):
        result['peak_status'] = 'gapped_window'
        return result
    if bounds is not None and (t[0] > bounds[0] or t[-1] < bounds[1]):
        result['peak_status'] = 'window_censored'
        return result
    peak = float(np.max(y))
    if peak <= base:
        result['peak_status'] = 'no_positive_excursion'
        return result
    maxima = np.flatnonzero(np.isclose(y, peak, rtol=1e-12, atol=1e-12))
    first, last = int(maxima[0]), int(maxima[-1])
    if first == 0 or last == len(t) - 1:
        result['peak_status'] = 'boundary_censored'
        return result
    if len(maxima) != last - first + 1:
        result['peak_status'] = 'multiple_equal_peaks'
        return result
    threshold = base + .5 * (peak - base)
    result.update({'peak_at': float((t[first] + t[last]) * .5), 'peak_status': 'identified',
                   'recession_half_m3s': float(threshold), 'recession_half_status': 'right_censored'})
    for hi in range(last + 1, len(t)):
        lo = hi - 1
        if y[lo] > threshold >= y[hi]:
            fraction = (y[lo] - threshold) / (y[lo] - y[hi])
            result['recession_half_at'] = float(t[lo] + fraction * (t[hi] - t[lo]))
            result['recession_half_status'] = 'identified'
            break
    return result


def metrics(times, observed, predicted, base, max_interval, *, include_volume=True, bounds=None):
    """Metrics on an already matched finite sample set, with no gap bridging."""
    t, obs, pred = [np.asarray(a, dtype=float) for a in (times, observed, predicted)]
    if not len(t):
        return {'pairs': 0}
    error = pred - obs
    dt = np.diff(t)
    covered = dt <= max_interval
    def volume(y):
        anomaly = np.maximum(y - base, 0)
        return float(np.sum((anomaly[1:] + anomaly[:-1]) * dt * .5 * covered))
    observed_timing = event_timing(t, obs, base, max_interval, bounds)
    predicted_timing = event_timing(t, pred, base, max_interval, bounds)
    def timing_error(key):
        a, b = observed_timing[key], predicted_timing[key]
        return (b - a) / 3600 if a is not None and b is not None else None
    variance = float(np.sum((obs - obs.mean()) ** 2))
    result = {'pairs': len(t), 'mae_m3s': float(np.mean(np.abs(error))),
        'rmse_m3s': float(np.sqrt(np.mean(error ** 2))), 'bias_m3s': float(error.mean()),
        'nse': float(1 - np.sum(error ** 2) / variance) if variance > 0 else None,
        'observed_peak_m3s': float(np.max(obs)), 'predicted_peak_m3s': float(np.max(pred)),
        **{f'observed_{key}': value for key, value in observed_timing.items()},
        **{f'predicted_{key}': value for key, value in predicted_timing.items()},
        'peak_error_hours': timing_error('peak_at'),
        'recession_half_error_hours': timing_error('recession_half_at'),
        'observed_excess_volume_covered_m3': volume(obs),
        'predicted_excess_volume_covered_m3': volume(pred),
        'volume_covered_hours': float(np.sum(dt[covered]) / 3600),
        'baseline_m3s': base}
    if not include_volume:
        for key in ('observed_excess_volume_covered_m3', 'predicted_excess_volume_covered_m3', 'volume_covered_hours'):
            del result[key]
    return result


def score(times, observed, forecasts, start, end, base, interval):
    mask = (times >= start) & (times < end) & np.isfinite(observed)
    available = int(mask.sum())
    for values in forecasts.values():
        mask &= np.isfinite(values)
    t, obs = times[mask], observed[mask]
    rows = {name: metrics(t, obs, values[mask], base, interval * 1.5, bounds=(start, end - interval))
            for name, values in forecasts.items()}
    # Daily means use identical native observation timestamps in every model.
    daily = {name: [] for name in forecasts}
    daily_obs, daily_t = [], []
    for day in sorted(set(((t - 7 * 3600) // DAY).astype(int))):
        use = ((t - 7 * 3600) // DAY).astype(int) == day
        if use.sum() < .8 * DAY / interval:
            continue
        daily_t.append(day * DAY + 7 * 3600)
        daily_obs.append(float(obs[use].mean()))
        for name, values in forecasts.items():
            daily[name].append(float(values[mask][use].mean()))
    return {'available_observations': available, 'matched_pairs': len(t),
        'excluded_missing_prediction': available - len(t),
        'predictor_classification': {name: ('not_independent_reconstruction' if name == 'reconstruction_not_independent'
                                         else 'withheld_target_hindcast') for name in forecasts},
        'event_timing_definitions': {
            'peak': 'Midpoint of a contiguous equal-maximum plateau bracketed by lower values.',
            'recession_half': 'First descending crossing after the identified crest of baseline + 0.5 * (own peak - baseline), linearly interpolated on matched support.',
            'censoring': 'Flat, separated equal crests, gaps, missing window edges or boundary maxima have no peak time; absent post-crest crossing has no recession time.',
            'daily_means': 'Daily aggregation is a separate statistic; no native volume or covered-hours metric is inferred from it.'},
        'hourly_or_quarter_hour': rows,
        'daily_mean': {name: metrics(daily_t, daily_obs, values, base, DAY * 1.5,
                                    include_volume=False, bounds=(start, end - DAY))
                       for name, values in daily.items()}}


def run(region_dir, data, output, element_m=1000):
    from fdmr_plugins.river_routing import fields, model
    from fdmr_plugins.river_routing.causal import Component, delayed, route
    from fdmr_runner import forecast
    from fdmr_runner.publish import river_chain
    from fdmr_runner.region import load_region
    from fdmr_store import ChannelMeasurement

    if not np.isfinite(element_m) or element_m <= 0:
        raise ValueError('element length must be positive and finite')
    if (region_dir / 'river.json').read_bytes() != (data / 'river_geometry.json').read_bytes():
        raise ValueError('region line differs from the frozen benchmark geometry')
    origin = stamp('2026-04-08T07:00:00Z')
    geometry_cutoff = stamp('2026-04-01T07:00:00Z')
    stop = stamp('2026-04-26T07:00:00Z')
    windows = {'release_pulse': (origin, stamp('2026-04-18T07:00:00Z')),
               'later_storm': (stamp('2026-04-20T07:00:00Z'), stop)}
    region = load_region(region_dir)
    gauges, chainage = river_chain(region_dir, 'river')
    db_path = data / 'observations.sqlite'
    with sqlite3.connect(db_path.resolve().as_uri() + '?mode=ro', uri=True) as db:
        def measurements(site):
            return [ChannelMeasurement(*r) for r in db.execute(
                'SELECT t,flow,area,width,velocity FROM channel_measurements '
                'WHERE source=? AND site=? AND t<? ORDER BY t', ('usgs', site, geometry_cutoff))]
        shapes = fields.fit_shapes(gauges, chainage, measurements,
            fields.channel_method(region, 'river'), now=geometry_cutoff)
    inputs = {g.site: read(db_path, g.source, g.site) for g in gauges}
    estimated = {g.site: set() for g in gauges}
    with (data / 'discharge.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            site = row['site'].removeprefix('USGS-')
            if site in estimated and 'ESTIMAT' in row['qualifier'].upper():
                estimated[site].add(stamp(row['time_utc']))
    bases = {site: baseline(t, q, origin) for site, (t, q) in inputs.items()}
    # Only pre-event mean discharge enters these current-model wave delays.
    records = [model.GaugeRecord(chainage[g.site], shapes[g.site], [bases[g.site]]) for g in gauges]
    length = max(chainage.values())
    elements = model.elements_for(length, element_m)
    _, _, _, travel = model._waves(elements, records, [list(r.flow) for r in records],
                                  [1.] * (len(records) - 1), [1.] * (len(records) - 1))
    def lag(x):
        return float(np.interp(x, [0, *[e.end for e in elements]], [0, *travel]))
    release_t, release_q = inputs[gauges[0].site]
    release_anomaly = release_q - bases[gauges[0].site]
    # FSB already includes Yuba. Bear joins below FSB; do not add Yuba again.
    specs = [
        ('clear', 19618.4, db_path, 'usgs', '11372000'),
        ('cow', 33722.3, db_path, 'usgs', '11374000'),
        ('cottonwood', 44660.0, db_path, 'usgs', '11376000'),
        ('battle', 47939.4, db_path, 'usgs', '11376550'),
        ('deer', 132012.7, db_path, 'usgs', '11383500'),
        ('feather_below_yuba', 353997.1, data / 'cdec_observations.sqlite', 'cdec', 'FSB'),
        ('bear', 353997.1, data / 'bear/observations.sqlite', 'usgs', '11424000'),
        ('american', 385813.1, db_path, 'usgs', '11446500')]
    tributaries = []
    for name, x, path, source, site in specs:
        t, q = read(path, source, site)
        tributaries.append((name, x, t, q, baseline(t, q, origin)))
    # The actual current model's reconstruction, clearly separated from skill.
    grid = np.arange(geometry_cutoff, stop, STEP)
    reconstruction_inputs = [model.GaugeRecord(chainage[g.site], shapes[g.site],
        forecast.on_grid(list(zip(*inputs[g.site])), geometry_cutoff, STEP, len(grid), max_gap_s=3600))
        for g in gauges]
    print('Building current all-gauge reconstruction comparator', flush=True)
    reconstruction = model.build(length, reconstruction_inputs, geometry_cutoff, STEP, element_m)
    rflow = np.asarray(reconstruction.flow)
    results, arrays = [], {}
    for g in gauges[1:]:
        t, observed = inputs[g.site]
        clean = observed.copy()
        clean[np.isin(t, list(estimated[g.site]))] = np.nan
        x, base = chainage[g.site], bases[g.site]
        components = [Component('release', release_t, release_anomaly, lag(x))]
        joined = []
        for name, at, tt, qq, initial in tributaries:
            if at <= x:
                components.append(Component(name, tt, qq - initial, lag(x) - lag(at)))
                joined.append(name)
        predicted = {
            'persistence': np.full(len(t), base),
            'release_no_lag': base + delayed(release_t, release_anomaly, t, 0, 3600),
            'release_physical_lag': base + delayed(release_t, release_anomaly, t, lag(x), 3600),
            'release_and_tributaries': base + route(components, t, 3600)}
        if g.site == '11377100':
            predicted['independent_cdfw_lag'] = base + delayed(release_t, release_anomaly, t, 7 * 3600 + 50 * 60, 3600)
        col = min(range(len(elements)), key=lambda i: abs(elements[i].mid - x))
        recon = delayed(grid, rflow[:, col], t, 0, STEP)
        predicted['reconstruction_not_independent'] = recon
        entry = {'site': g.site, 'name': g.name, 'chainage_m': x, 'wave_lag_hours': lag(x) / 3600,
                 'pre_origin_baseline_m3s': base, 'estimated_values_excluded': len(estimated[g.site]),
                 'tributaries': joined, 'windows': {}}
        for name, (start, end) in windows.items():
            entry['windows'][name] = score(t, clean, predicted, start, end, base, STEP)
        # The USGS native filtered series is a separate, non-tidal target.
        if g.site == '11447650':
            nt, nq = read(data / 'freeport_net/observations.sqlite', 'usgs', g.site, 'discharge_tidally_filtered')
            npred = {name: delayed(t, q, nt, 0, STEP) for name, q in predicted.items()
                     if name != 'reconstruction_not_independent'}
            entry['tidally_filtered'] = {name: score(nt, nq, npred, start, end, base, 3600)
                                        for name, (start, end) in windows.items()}
            entry['tidally_filtered_comparator_exclusions'] = {'reconstruction_not_independent':
                'Instantaneous all-gauge reconstruction has not had the equivalent USGS tidal filter applied.'}
        results.append(entry)
        arrays[f'{g.site}_times'] = t
        arrays[f'{g.site}_observed_m3s'] = clean
        arrays[f'{g.site}_reconstruction_m3s'] = recon
        for name, values in predicted.items():
            arrays[f'{g.site}_{name}_m3s'] = values
    output.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    def digest(path):
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest()
    sources = [db_path, data / 'discharge.csv', data / 'cdec_observations.sqlite',
        data / 'bear/observations.sqlite', data / 'freeport_net/observations.sqlite',
        data / 'river_geometry.json', data / 'input_gaps.json']
    result = {'schema': 1, 'experiment': 'perfect-operations hindcast with downstream target observations withheld',
        'origin': origin, 'geometry_cutoff': geometry_cutoff, 'geometry_built_after_event': True,
        'element_m': element_m, 'baseline': '72-hour mean strictly before origin, separately for each station/input',
        'lag': 'existing 1.5-times-water-speed relation on pre-event fitted geometry and pre-origin mean flows; no event fit',
        'source_sha256': {str(p): digest(p) for p in sources},
        'code_sha256': {str(p): digest(p) for p in (Path(__file__), Path(model.__file__),
            Path(fields.__file__), Path(__import__('fdmr_plugins.river_routing.causal', fromlist=['']).__file__))},
        'channel_shapes': {site: asdict(shape) for site, shape in shapes.items()},
        'gauges': results, 'input_gaps': json.loads((data / 'input_gaps.json').read_text()),
        'limitations': [
            'Actual future release and tributary observations are forcing: this is not an as-issued operations/weather forecast.',
            'Each scored station supplies only a pre-origin baseline to independent routes; its later observations enter verification only.',
            'All-gauge reconstruction consumes scored observations and is not independent predictive evidence.',
            'Tributary records are provisionally placed at their confluences without unmeasured travel from their gauges; FSB is34.220km upstream.',
            'Diversions, returns, ungauged inflow and channel storage are not closed; pre-event offsets are not measured future lateral flows.',
            'Pure translation preserves complete pulse volume but models no attenuation/backwater or solute dispersion.',
            'Freeport instantaneous targets include tides; the native USGS filtered quantity is also scored separately.',
            'Static November2026 line geography is post-event; all fitted hydraulic section measurements precede April1.',
            'A nearly flat tidal area-discharge fit at Freeport cannot justify derivative-based kinematic wave celerity.']}
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('region', 'data', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--element-m', type=float, default=1000)
    args = parser.parse_args()
    result = run(args.region, args.data, args.output, args.element_m)
    print(json.dumps([{'site': r['site'], 'lag_h': r['wave_lag_hours'],
        'pulse': {m: round(s['rmse_m3s'], 2) for m, s in r['windows']['release_pulse']['hourly_or_quarter_hour'].items()}}
        for r in result['gauges']], indent=2))
