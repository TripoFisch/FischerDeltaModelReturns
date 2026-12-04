"""Plot the fixed local-boundary tests and their simultaneous measured budgets."""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def plot(result_path, output):
    result = json.loads(Path(result_path).read_text(encoding='utf-8'))
    names = ['zero_transit', 'historical_proxy_speed_one', *result['plan']['cases']]
    labels = ['Whole river: zero tributary offset', 'Whole river: central old proxy',
              'Observed Verona: no delay', 'Observed Verona: old wave delay',
              'Old wave + American gauge offset', 'Material-delay stress',
              'Observed Verona: half wave delay', 'Old wave: absolute flux']
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5), gridspec_kw={'width_ratios': [1.15, 1.15, 1]}, constrained_layout=True)
    y = np.arange(len(names))
    for ax, (window, scores) in zip(axes[:2], result['scores']['instantaneous'].items(), strict=True):
        for offset, target, color, label in [(-.18, 'instantaneous', '#2374ab', 'Instantaneous'),
                                            (.18, 'tidally_filtered', '#ca8a2f', 'Tidally filtered')]:
            rows = result['scores'][target][window]['hourly_or_quarter_hour']
            ax.barh(y + offset, [rows[k]['rmse_m3s'] for k in names], height=.34, color=color, label=label)
        ax.set_yticks(y, labels if ax is axes[0] else [''] * len(y))
        ax.invert_yaxis()
        ax.set_title(window.replace('_', ' ').capitalize())
        ax.set_xlabel('RMSE (m³/s), matched across all cases')
        ax.grid(axis='x', alpha=.2)
        ax.spines[['top', 'right']].set_visible(False)
        ax.legend(fontsize=8)
    ax = axes[2]
    windows = list(result['overlapping_budgets'])
    yy = np.arange(len(windows))
    for offset, reach, color, label in [(-.18, 'wilkins_verona', '#337b59', 'Wilkins → Verona'),
                                       (.18, 'verona_freeport', '#9a5a90', 'Verona → Freeport')]:
        ax.barh(yy + offset, [result['overlapping_budgets'][w]['mean_residual_m3s'][reach] for w in windows],
                height=.34, color=color, label=label)
    ax.set_yticks(yy, [w.replace('_', ' ') + f"\n{result['overlapping_budgets'][w]['covered_hours']:g} h covered" for w in windows])
    ax.invert_yaxis()
    ax.set_title('Same-clock measured budget')
    ax.set_xlabel('Measured inflow − outflow (m³/s)\nUnresolved storage / missing flux / error')
    ax.axvline(0, color='#333333', lw=.7)
    ax.grid(axis='x', alpha=.2)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(fontsize=8, loc='lower left')
    fig.suptitle('Freeport: one fixed lag does not explain both April events', fontsize=14)
    fig.savefig(output, dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    plot(args.results, args.output)
