"""Static figure of the declared support partition; no score recomputation."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
result = json.loads((ROOT / 'evidence/results-t03-t04/comparison.json').read_text())
panels = result['versions']['supplemental_preorigin_primary_s6']['panels']
names = ('free', 'once_initialized', 'native_cadence', 'persistence', 'previous_24h_repeat', 'preceding_25h_mean')
labels = ('Free', 'Once initialized', 'Native boundary', 'Persistence', '24 h repeat', '25 h mean')
colors = ('#234e70', '#4383ac', '#3d8a83', '#cb8334', '#b25d32', '#873e54')
fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), sharex=True, sharey=True, layout='constrained')
for ax, (key, title) in zip(axes, (('fixed_intersection', 'Original seven pairs\nunchanged in later capture'),
                                 ('additions', 'Twelve added pairs'), ('new_full', 'All nineteen pairs'))):
    values = [panels[key]['all']['scores'][name]['mae'] for name in names]
    ax.barh(range(len(names)), values, color=colors)
    for i, value in enumerate(values):
        ax.text(value + 22, i, f'{value:,.1f}', va='center', fontsize=9)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel('MAE (µS/cm)')
    ax.set_xlim(0, 2300)
    ax.spines[['right', 'top']].set_visible(False)
    ax.grid(axis='x', alpha=.18)
    ax.set_axisbelow(True)
axes[0].set_yticks(range(len(labels)), labels)
axes[0].invert_yaxis()
fig.suptitle('Same frozen forecasts; expanded observation support changes the ranking', fontsize=14)
fig.supxlabel('Captures: 03:57 and 04:24 UTC, 6 Dec 2026. No accepted-value revisions on the original seven pairs.\nSupplemental pre-origin baseline version. Tiny sample; this is not a forecast-skill trend.', fontsize=9)
target = ROOT / 'evidence/support-expansion.png'
if target.exists():
    raise FileExistsError('Refusing to overwrite retained figure')
fig.savefig(target, dpi=150)
plt.close(fig)
