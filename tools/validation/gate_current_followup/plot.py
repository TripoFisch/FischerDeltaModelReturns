"""Small scientific figure from already computed panel metrics only."""
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt


def run(here):
    result = json.loads((here / 'evidence' / 'results.json').read_text())
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True, layout='constrained')
    for axis, group, title in zip(axes, ('all_depths', '30-60 m'), ('All measured depths', 'Deep cells: 30–60 m')):
        for method, color, label in (('zero', '#6b7280', 'Zero'), ('native', '#1565c0', 'Native 3D'), ('uniform', '#b95a00', 'Depth-uniform source control')):
            values = []
            for tid in range(32):
                panel = result['panels']['primary'][f'transect_{tid:02d}']
                panel = panel['all_depths'] if group == 'all_depths' else panel['depths'][group]
                values.append(panel['methods'][method]['equal_profile_rmse_m_s'])
            axis.plot(range(32), values, marker='o', markersize=3, linewidth=1.5, color=color, label=label)
        axis.set_title(title, loc='left', fontsize=11)
        axis.set_ylabel('Equal-profile vector RMSE (m/s)')
        axis.set_ylim(bottom=0)
        axis.grid(alpha=.2)
        for x in (10.5, 21.5):
            axis.axvline(x, color='#999999', linestyle=':', linewidth=1)
    axes[0].legend(frameon=False, ncol=3, fontsize=9)
    axes[1].set_xlabel('Chronological transect index (all 32 released February transects)')
    fig.suptitle('Gate currents: temporal brackets expose persistent vertical-profile error', fontsize=13)
    fig.text(.5, -.025, 'Conditional nominal-time comparison. Fixed source controls; no phase or amplitude fitting. Dotted lines mark frozen thirds.', ha='center', fontsize=9)
    fig.savefig(here / 'evidence' / 'transect-errors.png', dpi=150, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
