"""Figures of matched, rejected-diagnostic E3 scores; no selected masks."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1] / 'work/FischerDeltaModelReturns'
OUT = REPO / 'tools/validation/coastal_flux_e3_eval/evidence'
OUT.mkdir(exist_ok=True)
r = json.loads((HERE / 'eval-i2/radar-results.json').read_text())
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True, layout='constrained')
fig.suptitle('Coastal currents: conservation repair does not improve radar accuracy', fontsize=14, weight='bold')
for axis, panel, title in zip(axes, ('all_models', 'repeat_common'), ('All common observations', 'Same pairs with previous-day observation')):
    data = r['instantaneous'][panel]['all']['all']
    series = [('raw_surface2m', 'Remapped\nWCOFS', '#8796a5'), ('control_surface2m', 'Existing\ncontrol', '#226884'),
              ('E3_surface2m', 'E3\n(rejected)', '#ad351d'), ('zero_current', 'Zero\ncurrent', '#366c49')]
    if panel == 'repeat_common':
        series.append(('observed_repeat24h', 'Prior-day\nobservation', '#779944'))
    values = [data['scores'][key]['vector_rmse_mps'] for key, _, _ in series]
    bars = axis.bar([label for _, label, _ in series], values, color=[color for _, _, color in series], width=.65)
    axis.bar_label(bars, labels=[f'{v:.4f}' for v in values], padding=4, fontsize=10)
    axis.set_title(f"{title}\n{data['pairs']:,} matched vectors", fontsize=11)
    axis.set_ylim(0, .28)
    axis.grid(axis='y', alpha=.2)
    axis.set_axisbelow(True)
    axis.spines[['top', 'right']].set_visible(False)
axes[0].set_ylabel('Vector RMSE (m/s; lower is better)')
fig.text(.99, -.035, 'Fixed 2 m operator, 21 Nov–5 Dec retrospective sources. Radar assimilation dependence and vertical mismatch remain. No fresh holdout or forecast-skill claim.',
         ha='right', fontsize=9)
fig.savefig(OUT / 'current-comparison.png', dpi=145, bbox_inches='tight')
print(OUT / 'current-comparison.png')

curves_path = HERE / 'eval-i2/dye-curves.json'
if curves_path.exists():
    curves = json.loads(curves_path.read_text())
    scores = json.loads((HERE / 'eval-i2/dye-results.json').read_text())
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), layout='constrained')
    fig.suptitle('Matched dye replays: small, mixed coastal effects', fontsize=15, weight='bold')
    for row, (site, label) in enumerate((('richmond_deep', 'Deep Richmond'), ('gate_inside', 'Gate-inside'))):
        sets = {}
        for branch, color in (('control', '#226884'), ('E3', '#ad351d')):
            cases = sorted([c for c in scores['cases'] if c['site'] == site and c['mode'] == 'diffusive' and c['branch'] == branch],
                           key=lambda c: (c['phase_hour'], c['seed']))
            assert len(cases) == 12
            # Every phase/seed has exactly this common age range. No partial
            # tail average with a changing cohort is presented as one curve.
            limit = min(len(curves[c['name']]['hours']) for c in cases)
            sets[branch] = np.array([[v['current_outside_gate'] * 100 for v in curves[c['name']]['values'][:limit]] for c in cases])
            age = np.arange(1, limit + 1) / 24
            axes[row, 0].plot(age, sets[branch].mean(axis=0), color=color, label=branch, lw=1.4)
        delta = sets['E3'] - sets['control']
        axes[row, 1].fill_between(age, delta.min(axis=0), delta.max(axis=0), color='#ad351d', alpha=.18,
                                  label='Range across 12 paired cases')
        axes[row, 1].plot(age, delta.mean(axis=0), color='#ad351d', label='Mean paired change', lw=1.2)
        axes[row, 1].axhline(0, color='#444444', lw=.7)
        axes[row, 0].set_ylabel(f'{label}\nCurrently outside Gate (%)')
        axes[row, 1].set_ylabel('E3 − control (percentage points)')
        for axis in axes[row]:
            axis.axvline(7, color='#777777', ls=':', lw=1)
            axis.grid(alpha=.18)
            axis.spines[['top', 'right']].set_visible(False)
            axis.legend(fontsize=9, loc='upper left')
            axis.set_xlim(0, 13.25)
            axis.set_xlabel('Age since release (days)')
    fig.text(.99, -.025, '4 phases × 3 seeds; first 318 h shared by all cases. Shading is case variation, not a confidence interval. Chipps/Delta day-seven outside-Gate fraction is zero.',
             ha='right', fontsize=9)
    fig.savefig(OUT / 'dye-curves.png', dpi=145, bbox_inches='tight')
    print(OUT / 'dye-curves.png')
