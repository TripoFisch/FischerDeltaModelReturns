"""Full-mass native-engine tracer checks with independent hydraulic velocities.

Existing Maryland results stay unchanged. No predicted cloud is normalized
to the observation window, and no censored parcel disappears downstream.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tomllib
from itertools import pairwise
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'maryland_dye'
FT, MILE = .3048, 1609.344


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def density(t, c):
    t, c = np.asarray(t, float), np.asarray(c, float)
    if (t.ndim != 1 or c.shape != t.shape or len(t) < 2 or not np.isfinite(t).all()
            or not np.isfinite(c).all() or np.any(np.diff(t) <= 0) or np.any(c < 0)):
        raise ValueError('Finite ordered times and nonnegative aligned concentration required')
    area = float(np.trapezoid(c, t))
    if area <= 0:
        raise ValueError('Positive measured curve area required')
    return t, c / area, area


def curve_cdf(t, c, x):
    """Integral of a piecewise-linear density (not a point-mass approximation)."""
    t, c, _ = density(t, c)
    x = np.asarray(x, float)
    cum = np.r_[0., np.cumsum(np.diff(t) * (c[:-1] + c[1:]) / 2)]
    i = np.clip(np.searchsorted(t, x, side='right') - 1, 0, len(t) - 2)
    dx = np.clip(x - t[i], 0, t[i + 1] - t[i])
    slope = (c[i + 1] - c[i]) / (t[i + 1] - t[i])
    y = cum[i] + c[i] * dx + .5 * slope * dx * dx
    return np.where(x <= t[0], 0., np.where(x >= t[-1], 1., y))


def sample_curve(t, c, n, seed):
    """Stratified inverse-CDF draws, exact within each linear segment."""
    t, c, _ = density(t, c)
    if not isinstance(n, int) or n < 1:
        raise ValueError('Positive integer parcel count required')
    cum = np.r_[0., np.cumsum(np.diff(t) * (c[:-1] + c[1:]) / 2)]
    u = (np.arange(n) + np.random.default_rng(seed).random(n)) / n
    i = np.minimum(np.searchsorted(cum, u, side='right') - 1, len(t) - 2)
    v = u - cum[i]
    slope = (c[i + 1] - c[i]) / (t[i + 1] - t[i])
    root = np.sqrt(np.maximum(0., c[i] ** 2 + 2 * slope * v))
    dx = np.divide(2 * v, c[i] + root, out=np.zeros_like(v), where=c[i] + root > 0)
    return t[i] + dx


def curve_moments(t, c):
    """Exact first/second moments of the declared piecewise-linear density."""
    t, c, _ = density(t, c)
    width = np.diff(t)
    mass = width * (c[:-1] + c[1:]) / 2
    relative_first = width ** 2 * (c[:-1] + 2 * c[1:]) / 6
    relative_second = width ** 3 * (c[:-1] + 3 * c[1:]) / 12
    mean = float(np.sum(t[:-1] * mass + relative_first))
    # Center first to avoid subtracting two nearly equal large moments.
    offset = t[:-1] - mean
    variance = float(np.sum(offset ** 2 * mass + 2 * offset * relative_first + relative_second))
    return mean, float(np.sqrt(max(0., variance)))


def full_mass_summary(arrivals_h, observed_t, observed_c):
    """Metrics retain the original N even if arrivals are missing or outside sampling."""
    all_times = np.asarray(arrivals_h, float)
    if all_times.ndim != 1 or not len(all_times) or np.isinf(all_times).any():
        raise ValueError('Nonempty parcel times; only NaN may indicate censoring')
    finite = np.sort(all_times[np.isfinite(all_times)])
    n = len(all_times)
    t, c, _ = density(observed_t, observed_c)
    fractions = {'before_observed_window': float(np.count_nonzero(finite < t[0]) / n),
                 'within_observed_window': float(np.count_nonzero((finite >= t[0]) & (finite <= t[-1])) / n),
                 'after_observed_window': float(np.count_nonzero(finite > t[-1]) / n),
                 'horizon_censored': float((n - len(finite)) / n)}
    quantiles = {}
    for q in (.05, .5, .95, .99):
        rank = int(np.ceil(q * n)) - 1
        quantiles[f'p{int(q * 100):02d}_hours_since_injection'] = float(finite[rank]) if rank < len(finite) else None
    step = float(np.median(np.diff(t)))
    lo = min(t[0], finite[0]) if len(finite) else t[0]
    hi = max(t[-1], finite[-1]) if len(finite) else t[-1]
    edges = np.arange(np.floor(lo / step) * step, hi + 2 * step, step)
    counts, _ = np.histogram(finite, edges)
    model_density = counts / (n * np.diff(edges))
    obs_bin = np.diff(curve_cdf(t, c, edges)) / np.diff(edges)
    l1 = float(np.sum(np.abs(model_density - obs_bin) * np.diff(edges)))
    # This distance compares complete probability distributions only if all
    # model mass arrives. Observed shape is conditional on its sampled window.
    distance = None
    if len(finite) == n:
        grid = np.linspace(lo, hi, 20001)
        empirical = np.searchsorted(finite, grid, side='right') / n
        distance = float(np.trapezoid(np.abs(empirical - curve_cdf(t, c, grid)), grid))
    obs_mean, obs_sd = curve_moments(t, c)
    mean = float(finite.mean()) if len(finite) else None
    sd = float(finite.std()) if len(finite) else None
    return {'total_parcels': n, 'arrived_parcels': len(finite), 'mass_fractions': fractions,
            'mass_fraction_partition_error': sum(fractions.values()) - 1,
            'full_released_mass_quantiles': quantiles,
            'arrived_mass_conditional_centroid_hours': mean,
            'arrived_mass_conditional_sd_hours': sd,
            'observed_sampled_curve_centroid_hours': obs_mean,
            'observed_sampled_curve_sd_hours': obs_sd,
            'centroid_error_hours': mean - obs_mean if mean is not None and len(finite) == n else None,
            'spread_ratio': sd / obs_sd if sd is not None and obs_sd > 0 and len(finite) == n else None,
            'full_cdf_wasserstein_hours': distance,
            'full_histogram_l1_distance': l1 if len(finite) == n else None,
            'arrived_subdistribution_histogram_l1_distance': l1,
            'bin_width_hours': step,
            'predicted_peak_mass_fraction_per_hour': float(model_density.max()),
            'observed_peak_mass_fraction_per_hour': float(c.max()),
            'predicted_peak_hour': (float((edges[np.argmax(counts)] + edges[np.argmax(counts) + 1]) / 2)
                                    if len(finite) else None),
            'observed_peak_hour': float(t[np.argmax(c)]),
            'observation_endpoint_fraction_of_peak': [float(c[0] / c.max()), float(c[-1] / c.max())],
            'observed_tail_limitation': 'Observed unit-area shape is conditional on sampled concentration support; no zero unobserved tail or complete field recovery is claimed.'}, (edges, model_density, obs_bin)


def route(case, hydraulics, sites, variant, *, parcels, dt_seconds, seed, horizon_days, engine,
          release_times_seconds=None):
    rows = [r for r in hydraulics if r['case'] == case['case']]
    measured = [r['measured'] for r in rows if 'measured' in r]
    width, depth, measured_u = (float(np.mean([m[key] for m in measured])) * FT for key in ('B', 'D', 'V'))
    slopes = {r['site']: r.get('slope') for r in rows}
    lookup = {s['site']: s for s in case['sites']}
    first = lookup[sites[0]]
    times = sample_curve(first['time_hours'], first['conservative_ppb'], parcels, seed) * 3600
    if release_times_seconds is not None:
        times = np.asarray(release_times_seconds, dtype=float).copy()
        if (times.shape != (parcels,) or not np.isfinite(times).all()
                or np.any(np.diff(times) < 0) or np.any(times < 0)):
            raise ValueError('Ordered finite release times, one per parcel, required')
    end = max(first['time_hours']) * 3600 + horizon_days * 86400
    out, geometry = {}, []
    for a, b in pairwise(sites):
        sa, sb = lookup[a], lookup[b]
        length = (sb['distance_miles'] - sa['distance_miles']) * MILE
        if variant == 'measured_bridge_velocity':
            velocity = measured_u
        elif variant == 'dye_centroid_velocity_shape_only':
            velocity = length / ((sb['centroid_hours'] - sa['centroid_hours']) * 3600)
        else:
            raise ValueError('Unknown prespecified velocity variant')
        slope = float(np.mean([slopes[k] for k in (a, b) if slopes.get(k) is not None])) / 1000
        mixing = engine.transverse_mixings([velocity], [width], [depth], [engine.shear_velocity(depth, slope)])[0]
        valid = np.isfinite(times)
        arr = np.asarray(engine.reach_arrivals(times[valid].tolist(), length, velocity, width,
                         mixing, 0., dt_seconds, end, seed + b))
        if arr.shape != (int(valid.sum()),) or np.isinf(arr).any():
            raise ValueError('Native engine returned invalid arrivals')
        arr[arr > end] = np.nan
        times[valid] = arr
        out[b] = times.copy() / 3600
        geometry.append({'from_site': a, 'to_site': b, 'length_m': length, 'velocity_m_s': velocity,
                         'width_m': width, 'depth_m': depth, 'slope': slope, 'lateral_mixing_m2s': mixing,
                         'storage_ratio': 0., 'source_current_meter_measurements': measured})
    return out, geometry


def run(output, plan_path=HERE / 'field_curve_plan.json'):
    import fdmr_py

    output, plan_path = Path(output), Path(plan_path)
    if output.exists():
        raise FileExistsError('Use a new result directory')
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    source_paths = [SOURCE / 'curves.json', SOURCE / 'hydraulics.toml']
    source_hashes = {p.name: sha(p) for p in source_paths}
    curves = {c['case']: c for c in json.loads(source_paths[0].read_text(encoding='utf-8'))['cases']}
    hyd = tomllib.loads(source_paths[1].read_text(encoding='utf-8'))['site']
    rows, arrays = [], {}
    for case_id in plan['cases']:
        case = curves[case_id]
        lookup = {s['site']: s for s in case['sites']}
        initial = lookup[plan['sites'][0]]
        initial_conservative_mass = initial['discharge_cfs'] * np.trapezoid(initial['conservative_ppb'], initial['time_hours'])
        initial_raw_mass = initial['discharge_cfs'] * np.trapezoid(initial['observed_ppb'], initial['time_hours'])
        settings = [(variant, 'primary', plan) for variant in plan['variants']]
        if case_id in plan['convergence']['cases']:
            settings += [(plan['convergence']['variant'], 'convergence_' + str(k), check)
                         for k, check in enumerate(plan['convergence']['checks'])]
        for variant, label, setting in settings:
            settings_used = {k: setting[k] for k in ('parcels', 'dt_seconds', 'seed')}
            routed, geometry = route(case, hyd, plan['sites'], variant, **settings_used,
                horizon_days=plan['horizon_days_after_last_input'], engine=fdmr_py)
            for site_id, times in routed.items():
                site = lookup[site_id]
                metrics, histogram = full_mass_summary(times, site['time_hours'], site['conservative_ppb'])
                metrics['source_report_recovery_ratio'] = site['recovery']
                metrics['observed_conservative_mass_relative_to_first_site'] = float(site['discharge_cfs']
                    * np.trapezoid(site['conservative_ppb'], site['time_hours']) / initial_conservative_mass)
                metrics['observed_raw_mass_relative_to_first_site'] = float(site['discharge_cfs']
                    * np.trapezoid(site['observed_ppb'], site['time_hours']) / initial_raw_mass)
                key = f'case{case_id}_{variant}_{label}_site{site_id}'
                arrays[key + '_arrivals_h'] = times
                arrays[key + '_bin_edges_h'], arrays[key + '_pred_density_per_h'], arrays[key + '_obs_density_per_h'] = histogram
                arrays[key + '_observation_times_h'] = np.asarray(site['time_hours'])
                arrays[key + '_observation_conservative_ppb'] = np.asarray(site['conservative_ppb'])
                rows.append({'case': case_id, 'river': case['river'], 'date': case['date'], 'site': site_id,
                             'variant': variant, 'run': label, 'settings': settings_used,
                             'segments': geometry[:plan['sites'].index(site_id)], 'metrics': metrics})
    if source_hashes != {p.name: sha(p) for p in source_paths}:
        raise ValueError('Source curves changed')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'curves.npz', **arrays)
    result = {'schema': 1, 'plan': plan, 'plan_sha256': sha(plan_path), 'code_sha256': sha(__file__),
              'source_sha256': source_hashes, 'native_module_sha256': sha(fdmr_py.__file__),
              'curves_sha256': sha(output / 'curves.npz'), 'results': rows,
              'limitations': [
                  'Independent bridge velocity is a sparse point-section proxy; the reach area, pools and storage remain unmeasured.',
                  'Dye-centroid velocity comparator is conditioned on observed travel and tests shape only.',
                  'No mass is discarded or renormalized into the measurement window; unarrived mass remains censored.',
                  'Observed curves are normalized for shape; measured raw and conservative mass ratios are separately retained. Dye loss, sampling and incomplete mixing are not modeled reactions.',
                  'Each native reach call reinitializes transverse position, unlike an end-to-end persistent-lateral-state tracer; segment-interface uncertainty remains.',
                  'These Maryland events informed earlier engine development; they are not new independent holdouts or Sacramento validation.']}
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run(args.output)
    print(json.dumps({'output': str(args.output), 'rows': len(result['results']), 'plan_sha256': result['plan_sha256']}))
