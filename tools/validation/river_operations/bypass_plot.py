"""Plot measured bypass accounting on matched coverage, not forecast skill."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def plot(result, output):
    report = json.loads(Path(result).read_text())
    keys = ('pre_origin_72h', 'release_pulse', 'later_storm', 'independent_november')
    labels = ('April pre-origin', 'April release pulse', 'April later storm', 'November transfer')
    rows = [report['windows'][k]['all_available_case_common_support']['colusa_expanded_big_notch'] for k in keys]
    if any(r['covered_hours'] <= 0 for r in rows):
        raise ValueError('Figure requires measured common support in all four windows')
    x = np.arange(len(rows))
    fig, axes = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, gridspec_kw={'height_ratios': [1.15, 1]})
    old = [r['original_mean_residual_m3s']['wilkins_verona'] for r in rows]
    new = [r['changed_mean_residual_m3s']['wilkins_verona'] for r in rows]
    axes[0].bar(x - .19, old, .36, color='#7b8794', label='Original measured boundaries')
    axes[0].bar(x + .19, new, .36, color='#007f8b', label='Expanded Colusa volume + Big Notch')
    axes[0].set_title('Observed bypass terms improve or worsen the budget on the same intervals', loc='left', fontsize=13)
    axes[0].set_ylabel('Wilkins–Verona residual (m³/s)')
    axes[0].legend(loc='best', frameon=False, fontsize=9)
    for i, r in enumerate(rows):
        axes[0].annotate(f"{r['covered_hours']:g}/{r['window_hours']:g} h", (i, min(old[i], new[i])),
                         xytext=(0, -14), textcoords='offset points', ha='center', fontsize=9)
    axes[0].margins(y=.25)
    for i, (name, sign, color, label) in enumerate((('CDR', 1, '#228b55', 'Colusa Drain inflow'),
        ('RCS', -1, '#cf8b25', 'Minus signed Ridge Cut flow'), ('FWB', -1, '#9c496b', 'Minus Big Notch outflow'))):
        values = [sign * r['boundary_volume_covered_m3'][name] / (r['covered_hours'] * 3600) for r in rows]
        axes[1].bar(x + (i - 1) * .24, values, .23, color=color, label=label)
    axes[1].set_ylabel('Added signed mean flux (m³/s)')
    axes[1].legend(loc='best', frameon=False, fontsize=9)
    axes[1].set_xticks(x, labels)
    for ax in axes:
        ax.axhline(0, color='#344054', lw=.8)
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.18)
        ax.set_axisbelow(True)
    fig.text(.08, .015, 'Residual = measured inflow − outflow; includes unknown storage, laterals and gauge error.\n'
             'CDR − RCS expands the control volume; it is not measured Knights Landing gate flow.\n'
             'Fremont crest has no valid flow in these records. Big Notch below 500 cfs has reported uncertainty.', fontsize=9)
    fig.tight_layout(rect=(0, .095, 1, 1))
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=170, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.result, args.output)
