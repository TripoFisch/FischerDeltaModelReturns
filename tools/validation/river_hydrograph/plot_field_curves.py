"""Plot all three prespecified convergence cases without truncating early/late mass."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def plot(result_path, curves_path, output):
    result = json.loads(Path(result_path).read_text(encoding='utf-8'))
    if hashlib.sha256(Path(curves_path).read_bytes()).hexdigest() != result['curves_sha256']:
        raise ValueError('Curve archive does not match result')
    colors = {'measured_bridge_velocity': '#2374ab', 'dye_centroid_velocity_shape_only': '#c67d18'}
    labels = {'measured_bridge_velocity': 'Independent bridge-velocity proxy',
              'dye_centroid_velocity_shape_only': 'Dye-timed shape comparator'}
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), constrained_layout=True)
    with np.load(curves_path, allow_pickle=False) as arrays:
        for ax, case in zip(axes, result['plan']['convergence']['cases'], strict=True):
            for variant in result['plan']['variants']:
                row = next(r for r in result['results'] if r['case'] == case and r['site'] == 4
                           and r['run'] == 'primary' and r['variant'] == variant)
                key = f'case{case}_{variant}_primary_site4'
                edges = arrays[key + '_bin_edges_h']
                ax.stairs(arrays[key + '_pred_density_per_h'], edges, color=colors[variant], label=labels[variant])
                if variant == result['plan']['variants'][0]:
                    t = arrays[key + '_observation_times_h']
                    c = arrays[key + '_observation_conservative_ppb']
                    c = c / np.trapezoid(c, t)
                    ax.plot(t, c, color='#222222', lw=2, label='Field-observed sampled shape')
                    ax.set_title(f"{row['river']} · case {case}, {row['date']} · final sampling site", loc='left', fontsize=11)
            ax.set_ylabel('Fraction of tracer mass / hour')
            ax.set_xlabel('Hours since original injection')
            ax.grid(alpha=.2)
            ax.spines[['top', 'right']].set_visible(False)
    axes[0].legend(fontsize=8, loc='upper right')
    fig.suptitle('Numerical mass recovery does not establish correct river travel time', fontsize=14)
    fig.savefig(output, dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path)
    p.add_argument('curves', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    plot(args.results, args.curves, args.output)
