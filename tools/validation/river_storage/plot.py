"""Plot declared tangent-storage sensitivities on identical covered intervals."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(source, output):
    data = json.loads(Path(source).read_text())
    names = ['pre_origin_72h', 'release_pulse', 'later_storm', 'independent_november']
    labels = ['April 5–8', 'April 8–18\nrelease pulse', 'April 20–26\nstorm', 'Nov 17–Dec 1']
    colors = {'zero_storage': '#55616f', 'width_p10': '#7db8a5', 'width_median': '#187b61', 'width_p90': '#acd9cb'}
    descriptions = {'zero_storage': 'No channel storage', 'width_p10': 'Width p10 assumption',
                    'width_median': 'Median width assumption', 'width_p90': 'Width p90 assumption'}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.8), sharey=True)
    for ax, reach, title in zip(axes, ['wilkins_verona', 'verona_freeport'],
                               ['Wilkins → Verona (expanded boundaries)', 'Verona → Freeport'], strict=True):
        for j, (case, color) in enumerate(colors.items()):
            values = [data['windows'][name]['cases'][case]['unresolved_mean_m3s']['expanded'][reach] for name in names]
            ax.bar(np.arange(4) + (j - 1.5) * .19, values, width=.18, color=color, label=descriptions[case])
        ax.axhline(0, color='#333333', lw=.8)
        ax.set_xticks(np.arange(4), [label + '\n' + f"{data['windows'][name]['covered_hours']:g}/{data['windows'][name]['window_hours']:g} h"
                                   for name, label in zip(names, labels, strict=True)], fontsize=9)
        ax.set_title(title, fontsize=11)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
        ax.spines[['top', 'right']].set_visible(False)
    axes[0].set_ylabel('Mean (measured inflow − outflow − Δstorage), m³/s')
    fig.suptitle('Measured stage changes and fixed pre-April channel widths', fontsize=14)
    fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=2, bbox_to_anchor=(.5, .075), frameon=False, fontsize=9)
    fig.text(.5, .025, 'Each row uses identical covered intervals. Width cases are sensitivities, not uncertainty bounds.\n'
             'Tributary, drain, floodplain and bank storage remain unknown; this is accounting, not forecast skill.',
             ha='center', fontsize=9, color='#444444')
    fig.tight_layout(rect=(0, .18, 1, .94))
    fig.savefig(output, dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
