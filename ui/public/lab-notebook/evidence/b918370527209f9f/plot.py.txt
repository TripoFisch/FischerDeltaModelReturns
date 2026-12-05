"""Scientific figures from the retained regression logs and replay scores."""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
COLORS = {'baseline': '#a74732', 'repair': '#167b75'}


def manufactured(destination):
    values = {}
    pattern = r'shore-advection alongshore errors \(step seconds, metres\): (\[[^\n]+\])'
    for branch, filename in [('baseline', 'before-five.log'), ('repair', 'after-compute.log')]:
        text = (HERE/'shoreline/evidence'/filename).read_text()
        match = re.search(pattern, text)
        if match is None:
            raise ValueError('Missing executed manufactured result: '+filename)
        values[branch] = np.array(ast.literal_eval(match.group(1)), dtype=float)
    if not np.array_equal(values['baseline'][:, 0], [60, 30, 15]):
        raise ValueError('Unexpected regression step support')
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    x = np.arange(3)
    for branch, label in [('baseline', 'Original'), ('repair', 'Repaired')]:
        axes[0].plot(x, values[branch][:, 1], marker='o', lw=2.5, color=COLORS[branch], label=label)
    axes[0].set(xticks=x, xticklabels=['60 s', '30 s', '15 s'], xlabel='Internal timestep',
                ylabel='Artificial alongshore displacement (m)', title='Four-hour manufactured shoreline trajectory')
    axes[0].legend(frameon=False)
    for i, (_, error) in enumerate(values['baseline']):
        axes[0].annotate(f'{error:.3f} m', (i, error), xytext=(0, 10), textcoords='offset points', ha='center')
    divisions = np.array([1, 4, 20])
    original = 1-(1-1/divisions)**divisions
    exact = 1-np.exp(-1.0)
    axes[1].plot(x, original*100, marker='o', lw=2.5, color=COLORS['baseline'], label='Original law: expected fraction')
    axes[1].plot(x, np.repeat(exact*100, 3), marker='o', lw=2.5, color=COLORS['repair'], label='Repaired law = continuous solution')
    axes[1].set(xticks=x, xticklabels=['1 step', '4 steps', '20 steps'], xlabel='Divisions of the same turnover',
                ylabel='Captured dye (%)', title='Fixed-volume storage: analytical probability')
    axes[1].legend(frameon=False, fontsize=8)
    for ax in axes:
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.18)
    fig.suptitle('Confirmed numerical defects repaired — controlled problems, not field skill', fontsize=13)
    fig.savefig(destination/'manufactured-repairs.png', dpi=160)
    plt.close(fig)


def sensitivity(results, destination):
    rows = json.loads(Path(results).read_text())
    if rows['primary_168_complete'] is not True:
        raise ValueError('Full declared primary cohort required for the comparison figure')
    selected = {(r['branch'], r['site']): r for r in rows['three_seed_mean_timestep_comparisons']
                if r['steps_s'] == [30, 15] and r['branch'] in COLORS}
    sites = ['chipps', 'delta', 'richmond_deep', 'gate_inside']
    labels = ['Chipps', 'Delta', 'Richmond channel', 'Inside Golden Gate']
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4), layout='constrained')
    for ax, metric, title in zip(axes, ['current_outside_gate', 'delta_current'],
                                ['Currently outside Golden Gate', 'Currently in the Delta network'], strict=True):
        for branch, shift, name in [('baseline', -.18, 'Original'), ('repair', .18, 'Repaired')]:
            values = [100*selected[(branch, site)]['fractions'][metric]['time_mean_absolute'] for site in sites]
            bars = ax.bar(np.arange(4)+shift, values, width=.36, color=COLORS[branch], label=name)
            ax.bar_label(bars, fmt='%.3f', padding=3, fontsize=8)
        ax.axhline(.5, color='#5d6470', ls='--', lw=1, label='Existing 0.5-point screen')
        ax.set(xticks=np.arange(4), xticklabels=labels, ylabel='Mean absolute difference (percentage points)', title=title)
        ax.tick_params(axis='x', rotation=18)
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.18)
        ax.set_axisbelow(True)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle('30 s versus 15 s: three-seed mean dispersed clouds over 14 days', fontsize=13)
    fig.supxlabel('Same development event, phase 0, fixed 300 s exchange. Lower means less sensitivity, not greater observed accuracy.\nSelected inventories shown; three of 80 averaged checks still fail in each version across all metrics and both step comparisons.', fontsize=9)
    fig.savefig(destination/'dye-timestep-sensitivity.png', dpi=160)
    plt.close(fig)


def restarts(results, destination):
    data = json.loads(Path(results).read_text())
    if not data['success'] or data['cases'] != 24 or data['one_parcel_continuation_exact_points'] != 18:
        raise ValueError('Complete, exact-state restart diagnostic required')
    panels = data['panels']
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
    for p, color in zip(panels, ['#167b75', '#be7633', '#694b9a'], strict=True):
        label = f"Restart at {p['restart_h']} h"
        axes[0].plot([0, 1, 2], [p['error_vs_7p5_m'][s][-1] for s in ['60', '30', '15']],
                     marker='o', lw=2, color=color, label=label)
        for i, perturbation in enumerate(p['perturbations']):
            axes[1].plot([0, *p['hours_after_restart']], [1, *perturbation['gain']],
                         color=color, lw=1.8, alpha=.75,
                         ls='-' if i < 2 else '--', label=label if i == 0 else None)
    axes[0].set(xticks=[0, 1, 2], xticklabels=['60 s', '30 s', '15 s'], yscale='log',
                xlabel='Internal timestep', ylabel='Six-hour endpoint distance from 7.5 s path (m)',
                title='Local refinement is not consistently monotonic')
    axes[1].set(xlabel='Hours after identical-time restart', ylabel='Separation / initial 1 cm offset',
                title='Small position differences grow in the tidal field')
    axes[1].axhline(1, color='#777777', lw=.8)
    for ax in axes:
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.18)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle('Richmond: short numerical errors and path stretching both remain', fontsize=13)
    fig.supxlabel('24 supplemental runs. The 7.5 s path is a numerical reference, not truth. Solid/dashed perturbation lines: ±x / ±y; no forecast confidence claim.', fontsize=9)
    fig.savefig(destination/'richmond-restart-diagnostic.png', dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--results', type=Path)
    parser.add_argument('--restart', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    manufactured(args.output)
    if args.results:
        sensitivity(args.results, args.output)
    if args.restart:
        restarts(args.restart, args.output)


if __name__ == '__main__':
    main()
