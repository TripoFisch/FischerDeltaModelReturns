"""Select upstream-pulse/coverage windows without evaluating a candidate model."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
from common import HERE, causal, epoch, sha, sources

DAY = 86400


def choose(times, sampled, plan):
    t = np.asarray(times, float)
    step = plan['step_s']
    if len(t) < 2 or not np.all(np.diff(t) == step):
        raise ValueError('Exact regular native grid required')
    reports = []
    for stratum in plan['strata']:
        rows = []
        for origin in np.arange(epoch(stratum['first_origin_utc']), epoch(stratum['last_origin_utc']) + 1, DAY):
            end = origin + plan['score_days'] * DAY
            coverage = {}
            for name, pre in [('11425500', 7), ('american', 7), ('11447650', 2)]:
                mask = (t >= origin - pre * DAY) & (t < end + plan['filter_padding_days'] * DAY)
                expected = (plan['score_days'] + plan['filter_padding_days'] + pre) * DAY // step
                coverage[name] = float(np.isfinite(sampled[name][mask]).sum() / expected)
            support = min(coverage.values())
            grade = 2 if support == 1. else (1 if support >= plan['minimum_primary_coverage'] else 0)
            before = sampled['11425500'][(t >= origin - 3*DAY) & (t < origin)]
            baseline = float(np.nanmean(before)) if np.isfinite(before).sum() >= .8 * 3*DAY/step else None
            pulse = sampled['11425500'][(t >= origin) & (t < end)]
            closed, amplitude, peak_day, recession_day = False, None, None, None
            if baseline is not None and len(pulse) == plan['score_days'] * DAY // step and np.isfinite(pulse).all():
                daily = pulse.reshape(plan['score_days'], DAY // step).mean(axis=1)
                maximum = float(daily.max())
                tops = np.flatnonzero(np.isclose(daily, maximum, rtol=1e-12, atol=1e-12))
                first, last = int(tops[0]), int(tops[-1])
                amplitude = maximum - baseline
                peak_day = .5 * (first + last)
                later = np.flatnonzero(daily[last+1:] <= baseline + .5 * amplitude)
                recession_day = int(last + 1 + later[0]) if len(later) else None
                closed = (1 <= first <= last <= 10 and len(tops) == last-first+1
                          and amplitude >= max(plan['pulse_minimum_m3s'], plan['pulse_minimum_fraction'] * baseline)
                          and recession_day is not None)
            rows.append({'origin_utc': datetime.fromtimestamp(origin, timezone.utc).isoformat(),
                'origin': int(origin), 'end': int(end), 'coverage': coverage, 'minimum_coverage': support,
                'support_class': grade, 'upstream_closed_pulse': bool(closed),
                'upstream_baseline_m3s': baseline, 'upstream_excess_m3s': amplitude,
                'upstream_daily_peak_day': peak_day, 'upstream_daily_recession_day': recession_day})
        grade = max(r['support_class'] for r in rows)
        eligible = [r for r in rows if r['support_class'] == grade] if grade else []
        pulses = [r for r in eligible if r['upstream_closed_pulse']]
        selected = (min(pulses, key=lambda r: (-r['upstream_excess_m3s'], r['origin'])) if pulses else
                    min(eligible, key=lambda r: (-r['minimum_coverage'], r['origin'])) if eligible else None)
        reports.append({'stratum': stratum['name'], 'selection_status': 'closed_upstream_pulse' if pulses else
                        'non_pulse_coverage_control' if selected else 'no_support', 'selected': selected, 'candidates': rows})
    return reports


def run(observations, output, plan_path=HERE / 'selection_plan.json'):
    output, plan_path = Path(output), Path(plan_path)
    if output.exists():
        raise FileExistsError('Keep prior selection; choose a fresh output path')
    plan = json.loads(plan_path.read_text())
    series, quality, receipt = sources(observations, plan_path)
    t = np.arange(epoch(plan['download_start_utc']), epoch(plan['download_end_utc']), plan['step_s'], dtype=float)
    sampled = {n: causal.model.sample(series[n], t) for n in ('11425500', 'american', '11447650')}
    report = {'schema': 1, 'selected_at_utc': datetime.now(timezone.utc).isoformat(),
        'classification': 'Selection uses upstream values and target availability only; no candidate model evaluated',
        'source_closure': receipt, 'code_sha256': {'select_events.py': sha(__file__), 'common.py': sha(HERE / 'common.py')},
        'source_quality': {n: {k: v for k, v in q.items() if k not in ('finite_min_m3s', 'finite_max_m3s')} for n, q in quality.items()},
        'strata': choose(t, sampled, plan)}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'selection_sha256': sha(output), 'selected': [{k: s[k] for k in ('stratum', 'selection_status', 'selected')} for s in report['strata']]}), flush=True)
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('observations', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    run(args.observations, args.output)
