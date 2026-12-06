"""Plot complete common-time error and all distinct method-cost comparisons."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('audit', type=Path); p.add_argument('output', type=Path)
    args = p.parse_args(); report = json.loads((args.audit/'report.json').read_text())
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.4), constrained_layout=True)
    for method, label, color, marker in [('fixed-0.125', 'Fixed max 0.125 s', '#a9692b', '^'),
                                       ('fixed-0.0625', 'Fixed max 0.0625 s', '#865a9f', 's'),
                                       ('adaptive', 'Adaptive two half steps', '#267e9e', 'o')]:
        case = next(c for c in report['cases'] if c['method'] == method and 'coupled30-early-midpoint' in c['source_ids'])
        with np.load(args.audit/(case['id']+'-signed-errors.npz')) as data:
            axes[0].plot(data['time_s']/3600, 100*data['relative_state_error'], color=color, label=label)
        cases = [c for c in report['cases'] if c['method'] == method]
        axes[1].scatter([c['cpu_seconds'] for c in cases], [100*c['maximum_relative_state_error'] for c in cases],
                        color=color, marker=marker, s=29, alpha=.8, label=label)
    axes[0].set(xlabel='Elapsed hours', ylabel='Weighted state error (%)', title='Retained 30 s clock: every original timestamp')
    axes[0].legend(fontsize=8, loc='upper left')
    axes[1].set(xlabel='Integration CPU seconds (artifact I/O excluded)', ylabel='Maximum common-time state error (%)',
                title='All 22 distinct controls per method', xscale='log', yscale='log')
    axes[1].text(.03, .06, 'Null-mode results remain at the numerical floor', transform=axes[1].transAxes, fontsize=8)
    for ax in axes:
        ax.axhline(2.5, color='#555555', ls='--', lw=1)
        ax.grid(alpha=.2)
    axes[0].text(.98, .14, 'Dashed: declared 2.5% target', transform=axes[0].transAxes, ha='right', fontsize=8,
                 bbox={'facecolor': 'white', 'alpha': .85, 'edgecolor': 'none'})
    fig.suptitle('Manufactured midpoint time accuracy — exact semidiscrete reference, no native or field-skill claim', fontsize=12)
    fig.savefig(args.output, dpi=170)


if __name__ == '__main__':
    main()
