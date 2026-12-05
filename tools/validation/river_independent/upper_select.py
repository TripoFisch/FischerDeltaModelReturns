"""Select new upper-reach pulse dates without examining any model predictions."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from common import HERE, causal, epoch, sha, sources
from select_events import DAY, choose


def upper_choose(times, sampled, plan, cohort):
    """Wilkins values only; every other station contributes a finite mask only."""
    t = np.asarray(times, float)
    upstream = sampled[plan['upstream']]
    # Reuse the immutable original pulse test, without inserting a target value.
    pulse_plan = plan | {'strata': [cohort]}
    pulse_rows = choose(t, {n: upstream for n in ('11425500', 'american', '11447650')}, pulse_plan)[0]['candidates']
    exclusions = [(epoch(a), epoch(b)) for a, b in plan['excluded_score_intervals_utc']]
    candidates = []
    for row in pulse_rows:
        origin, end = row['origin'], row['end']
        mask = (t >= origin - plan['coverage_history_days'] * DAY) & (t < end + plan['filter_padding_days'] * DAY)
        expected = (plan['score_days'] + plan['coverage_history_days'] + plan['filter_padding_days']) * DAY // plan['step_s']
        coverage = {n: float(np.isfinite(sampled[n][mask]).sum() / expected) for n in plan['coverage_stations']}
        overlapping = [[int(a), int(b)] for a, b in exclusions if origin < b and end > a]
        complete = min(coverage.values()) == 1.0
        eligible = complete and not overlapping and row['upstream_closed_pulse']
        candidates.append(row | {'coverage': coverage, 'minimum_coverage': min(coverage.values()),
            'support_class': 2 if complete else 0, 'excluded_score_intersections': overlapping,
            'eligible': bool(eligible)})
    eligible = [r for r in candidates if r['eligible']]
    selected = min(eligible, key=lambda r: (-r['upstream_excess_m3s'], r['origin'])) if eligible else None
    return {'stratum': cohort['name'], 'selection_status': 'closed_upstream_pulse' if selected else 'no_eligible_closed_pulse',
        'selected': selected, 'candidates': candidates,
        'counts': {'considered': len(candidates), 'score_overlap_excluded': sum(bool(r['excluded_score_intersections']) for r in candidates),
            'nonoverlapping': sum(not r['excluded_score_intersections'] for r in candidates),
            'nonoverlapping_complete': sum(not r['excluded_score_intersections'] and r['support_class'] == 2 for r in candidates),
            'nonoverlapping_pulses_any_coverage': sum(not r['excluded_score_intersections'] and r['upstream_closed_pulse'] for r in candidates),
            'eligible_closed_pulses': len(eligible)}}


def run(observations_root, output, plan_path=HERE / 'upper_plan.json'):
    output, plan_path = Path(output), Path(plan_path)
    if output.exists():
        raise FileExistsError('Preserve prior selection; choose a new output')
    plan = json.loads(plan_path.read_text())
    report = {'schema': 1, 'selected_at_utc': datetime.now(timezone.utc).isoformat(),
        'plan_sha256': sha(plan_path), 'classification': plan['classification'],
        'code_sha256': {name: sha(HERE / name) for name in ('upper_select.py', 'select_events.py', 'common.py')},
        'cohorts': {}}
    for cohort in plan['cohorts']:
        source_plan = HERE / cohort['source_plan']
        if sha(source_plan) != cohort['source_plan_sha256']:
            raise ValueError('Frozen source plan changed')
        source_config = json.loads(source_plan.read_text())
        series, quality, closure = sources(Path(observations_root) / cohort['source_directory'], source_plan)
        t = np.arange(epoch(source_config['download_start_utc']), epoch(source_config['download_end_utc']), plan['step_s'], dtype=float)
        sampled = {n: causal.model.sample(series[n], t) for n in plan['coverage_stations']}
        report['cohorts'][cohort['name']] = {'source_closure': closure,
            'source_quality': {n: {k: v for k, v in q.items() if k not in ('finite_min_m3s', 'finite_max_m3s')}
                for n, q in quality.items() if n in plan['coverage_stations']},
            **upper_choose(t, sampled, plan, cohort)}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'selection_sha256': sha(output), 'cohorts': {n: {k: c[k] for k in ('selection_status', 'selected', 'counts')}
        for n, c in report['cohorts'].items()}}), flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observations_root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--plan', type=Path, default=HERE / 'upper_plan.json')
    args = parser.parse_args()
    run(args.observations_root, args.output, args.plan)
