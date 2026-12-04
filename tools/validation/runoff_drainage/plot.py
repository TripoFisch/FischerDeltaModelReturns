"""Display both the new February gain and the January water-volume regression."""
import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np


def plot(results, trajectories, output):
    report = json.loads(results.read_bytes())
    data = np.load(trajectories)
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.2), layout='constrained')
    choices = [('observed', 'USGS observed', '#222222'), ('static_storage', 'Previous static soil storage', '#d55e00'),
               (report['primary_case'], 'Declared drainage + slow return', '#0072b2')]
    for row, name in enumerate(['january2026', 'february2026']):
        t = [datetime.fromtimestamp(float(t), UTC) for t in data[name + '__time']]
        obs = data[name + '__observed']
        mask = np.isfinite(obs)
        for key, label, color in choices:
            values = data[name + '__' + key]
            axes[row, 0].plot(t, values, label=label, color=color, lw=1.5)
            covered = np.cumsum(np.where(mask, values * 3600 / 1e6, 0))
            axes[row, 1].plot(t, np.where(mask, covered, np.nan), label=label, color=color, lw=1.5)
        title = 'January 2026: previous comparison' if row == 0 else 'February 2026: new transfer month'
        axes[row, 0].set_title(title, loc='left', fontsize=11)
        axes[row, 0].set_ylabel('Discharge (m³/s)')
        axes[row, 1].set_title(f'Covered volume: {int(mask.sum())}/{len(mask)} observed hours', loc='left', fontsize=11)
        axes[row, 1].set_ylabel('Cumulative covered volume (million m³)')
        for ax in axes[row]:
            ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=4, maxticks=7, tz=UTC))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d', tz=UTC))
            ax.grid(alpha=.2)
            ax.set_ylim(bottom=0)
            ax.spines[['top', 'right']].set_visible(False)
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle('Continuous drainage improves February timing, but return-water volume is unresolved\nObserved forcing; fixed parameters; no production promotion', fontsize=13)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('results', 'trajectories', 'output'):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    plot(args.results, args.trajectories, args.output)
