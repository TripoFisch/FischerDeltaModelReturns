"""Plot saved river comparisons and covered water-budget residuals.

No network or model execution occurs. Requires numpy and matplotlib.
python tools/validation/river_budget/plot.py RESULTS.json [--ablation RESULTS.json]
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.colors as colors
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[3]
PRIMARY_CASES = (
    ('historical_proxy_speed_half', '0.5× wave speed\nSlower transit'),
    ('historical_proxy_speed_one', '1× wave speed\nCentral assumption'),
    ('historical_proxy_speed_double', '2× wave speed\nFaster transit'),
)
TARGETS = (('11425500', 'Verona', False), ('11447650', 'Freeport', False),
           ('11447650', 'Freeport, filtered', True))
WINDOWS = (('release_pulse', 'Release pulse'), ('later_storm', 'Later storm'))
REACHES = (('keswick_bend', 'Keswick → Bend'), ('bend_colusa', 'Bend → Colusa'),
           ('colusa_wilkins', 'Colusa → Wilkins'), ('wilkins_verona', 'Wilkins → Verona'),
           ('verona_freeport', 'Verona → Freeport'))


def read(path):
    result = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(result.get('gauges'), dict) or not isinstance(result.get('transit_cases', {}).get('cases'), dict):
        raise ValueError('Expected a saved river-budget comparison result')
    return result


def comparison_rows(result, cases):
    """Percent RMSE changes on each report's own common scoring cohort."""
    changes, absolute, labels = [], [], []
    for site, name, filtered in TARGETS:
        windows = result['gauges'][site]['tidally_filtered' if filtered else 'windows']
        for window, title in WINDOWS:
            row = windows[window]
            scores = row['hourly_or_quarter_hour']
            count = row['matched_pairs']
            selected = [scores[key] for key, _ in cases]
            zero = scores['zero_transit']
            if type(count) is not int or count <= 0 or any(s['pairs'] != count for s in [zero, *selected]):
                raise ValueError('Every displayed case must use its stated common cohort')
            baseline = float(zero['rmse_m3s'])
            values = np.asarray([s['rmse_m3s'] for s in selected], dtype=float)
            if not np.isfinite(values).all() or (values < 0).any() or not np.isfinite(baseline) or baseline < 0:
                raise ValueError('RMSE must be finite and nonnegative')
            changes.append(100 * (values / baseline - 1) if baseline else np.full(len(values), np.nan))
            absolute.append(values)
            cadence = 'hourly' if filtered else '15-min'
            labels.append(f'{name} · {title}\nZero: {baseline:.1f} m³/s · n={count} {cadence}')
    return np.asarray(changes), np.asarray(absolute), labels


def heatmap(fig, ax, result, cases, title, norm):
    changes, absolute, labels = comparison_rows(result, cases)
    cmap = plt.get_cmap('RdBu_r').copy()
    cmap.set_bad('#eeeeee')
    shown = ax.imshow(changes, cmap=cmap, norm=norm, aspect='auto')
    ax.set_xticks(np.arange(len(cases)), [label for _, label in cases])
    ax.set_yticks(np.arange(len(labels)), labels)
    ax.tick_params(length=0, axis='both', pad=8)
    ax.xaxis.tick_top()
    ax.set_title(title, loc='left', fontsize=11, pad=46)
    ax.set_xticks(np.arange(-.5, len(cases), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(labels), 1), minor=True)
    ax.grid(which='minor', color='white', linewidth=2)
    ax.tick_params(which='minor', bottom=False, left=False, top=False)
    for i in range(len(labels)):
        for j in range(len(cases)):
            value = changes[i, j]
            text = f'{value:+.1f}%\n{absolute[i, j]:.1f} m³/s' if np.isfinite(value) else f'Undefined %\n{absolute[i, j]:.1f} m³/s'
            intensity = norm(value) if np.isfinite(value) else .5
            ax.text(j, i, text, ha='center', va='center', fontsize=9,
                    color='white' if intensity < .19 or intensity > .82 else '#17212b')
    bar = fig.colorbar(shown, ax=ax, fraction=.035, pad=.025, aspect=24)
    bar.set_label('RMSE change (%) · lower improves', fontsize=9)
    return {'cases': [name for name, _ in cases], 'rows': len(labels)}


def budget(ax, result, title):
    y = np.arange(len(REACHES))
    palette = ('#0072B2', '#D55E00')
    all_values = []
    for index, (window, label) in enumerate(WINDOWS):
        values, coverage = [], []
        for reach, _ in REACHES:
            row = result['ledgers'][reach]['windows'][window]
            value, fraction = row['unresolved_mean_m3s_on_covered_support'], row['coverage_fraction']
            if value is None or not np.isfinite(value) or not 0 < fraction <= 1:
                raise ValueError('Budget panel requires finite residuals on known covered support')
            values.append(value)
            coverage.append(100 * fraction)
        all_values.extend(values)
        positions = y + (index - .5) * .34
        ax.barh(positions, values, height=.30, color=palette[index], label=label, zorder=3)
        for yy, value, percent in zip(positions, values, coverage):
            ax.annotate(f'{value:+.1f} · {percent:.1f}%', (value, yy),
                        xytext=(-5 if value < 0 else 5, 0), textcoords='offset points',
                        ha='right' if value < 0 else 'left', va='center', fontsize=9, color='#17212b')
    left, right = min(0., min(all_values)), max(0., max(all_values))
    span = max(right - left, 1.)
    ax.set_xlim(left - span * .32, right + span * .44)
    ax.set_yticks(y, [name for _, name in REACHES])
    ax.invert_yaxis()
    ax.axvline(0, color='#555555', lw=.9)
    ax.grid(axis='x', color='#dddddd', lw=.6, zorder=0)
    ax.set_title(title, loc='left', fontsize=11, pad=16)
    ax.set_xlabel('Measured inflow − outflow, mean m³/s over covered intervals\nBar labels: residual · time coverage; rows have different coverage and must not be summed', fontsize=9)
    ax.legend(loc='upper right', frameon=False, fontsize=9)


def ablation_cases(result):
    cases = result['transit_cases']['cases']
    selected = (
        ('historical_proxy_speed_one', 'All three tributaries\nCentral assumption'),
        ('central_feather_bear_only', 'Feather + Bear only\nCentral assumption'),
        ('central_american_only', 'American only\nCentral assumption'),
    )
    if any(name not in cases for name, _ in selected):
        raise ValueError('Ablation report must include the central joint and both component cases')
    if result.get('analysis_stage') != 'exploratory_component_ablation_after_phase1':
        raise ValueError('Component ablation must be identified as exploratory after phase 1')
    return selected


def plot(result_path, output, ablation_path=None):
    result_path, output = Path(result_path), Path(output)
    primary = read(result_path)
    inputs = [result_path]
    ablation = None
    if ablation_path is not None:
        ablation_path = Path(ablation_path)
        ablation = read(ablation_path)
        for key in ('origin', 'geometry_cutoff', 'windows', 'source_sha256', 'transit_plan_sha256'):
            if ablation.get(key) != primary.get(key):
                raise ValueError(f'Primary and ablation reports differ in {key}')
        inputs.append(ablation_path)
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    if len(hashes) != len(inputs):
        hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.titleweight': 'bold', 'savefig.facecolor': 'white'})
    panels = 3 if ablation is not None else 2
    fig = plt.figure(figsize=(12.8, 14.5 if ablation is not None else 10.2))
    grid = fig.add_gridspec(panels, 1, height_ratios=([1.18, 1.18, 1] if panels == 3 else [1.18, 1]),
                           hspace=.60 if panels == 3 else .55)
    all_changes = [comparison_rows(primary, PRIMARY_CASES)[0].ravel()]
    if ablation is not None:
        all_changes.append(comparison_rows(ablation, ablation_cases(ablation))[0].ravel())
    finite = np.concatenate(all_changes)
    finite = finite[np.isfinite(finite)]
    high = max(25., float(np.ceil(finite.max() / 25) * 25)) if len(finite) else 25.
    low = min(-25., float(np.floor(finite.min() / 25) * 25)) if len(finite) else -25.
    # Both panels share a scale; separate halves keep zero neutral even when
    # a regression exceeds 100%.
    norm = colors.TwoSlopeNorm(vmin=low, vcenter=0., vmax=high)
    summary = {'source_sha256': hashes}
    summary['primary'] = heatmap(fig, fig.add_subplot(grid[0]), primary, PRIMARY_CASES,
                                 'A  Prespecified timing sensitivity · same samples within each row', norm)
    if ablation is not None:
        summary['ablation'] = heatmap(fig, fig.add_subplot(grid[1]), ablation, ablation_cases(ablation),
                                      'B  Exploratory component ablation after phase 1 · own matched zero baseline', norm)
    budget(fig.add_subplot(grid[-1]), primary,
           ('C' if ablation is not None else 'B') + '  Same-clock water budget · residual remains storage, missing flux and measurement error')
    fit = primary['transit_cases']['fits']['gridley_historical']
    years = [datetime.fromtimestamp(fit[key], timezone.utc).year for key in ('first_measurement_t', 'last_measurement_t')]
    american_r2 = primary['transit_cases']['fits']['american']['log_area_r2']
    period = datetime.fromtimestamp(primary['origin'], timezone.utc).strftime('%B %Y')
    fig.suptitle('Sacramento–Delta river budget and timing comparisons', fontsize=15, weight='bold', y=.985)
    fig.text(.24, .952 if panels == 2 else .962,
             f'{period} · Blue cells improve RMSE; red cells worsen it. Cell labels also give absolute error.', fontsize=10, color='#39434c')
    fig.subplots_adjust(left=.24, right=.95, top=.86 if panels == 2 else .90,
                        bottom=.14 if panels == 2 else .10)
    fig.text(.055, .022,
             f'Observed future releases and tributaries: a known-input hindcast, not an as-issued forecast. Gridley proxy geometry: {years[0]}–{years[1]}.\n'
             f'Timing cases scale a declared 1.5 × water-speed law; they are not probabilities or solute travel times. American log-area fit R² = {american_r2:.2f}.\n'
             'RMSE does not establish peak/recession timing. Covered excess-water volumes do not establish a complete spill hydrograph.',
             fontsize=9, color='#39434c', linespacing=1.6)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, metadata={'Description': json.dumps(summary, sort_keys=True)})
    plt.close(fig)
    return {'output': str(output), **summary}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', type=Path)
    parser.add_argument('--ablation', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/quality/river-budget-validation.png')
    args = parser.parse_args()
    print(json.dumps(plot(args.results, args.output, args.ablation), indent=2))
