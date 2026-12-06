"""Compact figure from frozen scored masks, with no fitting or new selection."""
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def run(here):
    result = json.loads((here / 'evidence' / 'results.json').read_text())
    common = result['cell_panels']['all_finite']['all_common']['campaign']['all_depths']['methods']
    branches = ['native', 'physical_first_patch', 'sigma_first_patch', 'uniform_native']
    labels = ['Native', 'Physical first', 'Sigma first', 'Uniform control']
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5), layout='constrained')
    x = np.arange(4)
    for shift, metric, label, color in [(-.18, 'vector_rmse_m_s', 'Cell weighted', '#21717e'),
                                       (.18, 'equal_profile_rmse_m_s', 'Equal profile', '#bc6946')]:
        axes[0].bar(x + shift, [common[b][metric] for b in branches], .36, label=label, color=color)
    axes[0].set_xticks(x, labels, rotation=15)
    axes[0].set_ylabel('Vector RMSE (m/s; lower is better)')
    axes[0].set_title('297,755 shared cells / 9,824 profiles')
    axes[0].legend(fontsize=8, frameon=False)
    coverage = [result['view_panels']['all_finite'][v]['minimum_bracket_mass_quantiles_positive']['median']
                for v in ('mean', 'surface', 'bed')]
    axes[1].bar(['Mean', 'Surface', 'Bed'], coverage, color='#21717e')
    axes[1].axhline(1, color='#bc6946', ls='--', label='Full kernel coverage')
    axes[1].set_ylim(0, 1.12)
    axes[1].set_ylabel('Median minimum bracket coverage')
    axes[1].set_title('No profile covers a complete published view')
    axes[1].legend(fontsize=8, frameon=False)
    for axis in axes:
        axis.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Gate operator ladder: conditional historical diagnostics', fontsize=13)
    fig.savefig(here / 'evidence' / 'operator-ladder.png', dpi=160)


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
