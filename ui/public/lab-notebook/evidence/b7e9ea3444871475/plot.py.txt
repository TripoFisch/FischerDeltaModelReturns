"""Plot all scored blocks without drawing across unsupported source gaps."""
from datetime import datetime, timezone
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as dates
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
folder = root / 'verification-final/results'
result = json.loads((folder / 'results.json').read_text())
fig, axes = plt.subplots(2, 2, figsize=(12, 6.6), constrained_layout=True)
for row, period in enumerate(('april', 'november')):
    first = True
    for block in result['blocks']:
        if block['period'] != period or block['status'] != 'scored':
            continue
        with np.load(folder / block['witness']) as data:
            keep = data['times'] >= block['scored_start_utc_s']
            t = [datetime.fromtimestamp(float(x), timezone.utc) for x in data['times'][keep]]
            q0, q1 = data['before_q'][keep, -1], data['after_q'][keep, -1]
        axes[row, 0].plot(t, q0, color='#616a78', ls='--', lw=1.5, label='Before: Bear omitted' if first else None)
        axes[row, 0].plot(t, q1, color='#007d8a', lw=1.7, label='After: routed Bear included' if first else None)
        axes[row, 1].plot(t, q1-q0, color='#b95818', lw=1.5)
        first = False
    for col in range(2):
        axes[row, col].grid(alpha=.22)
        axes[row, col].set_ylabel('Discharge (m³/s)')
        locator = dates.AutoDateLocator(minticks=4, maxticks=7)
        axes[row, col].xaxis.set_major_locator(locator)
        axes[row, col].xaxis.set_major_formatter(dates.ConciseDateFormatter(locator))
    axes[row, 0].set_title(period.title() + ': Feather mouth in the controlled replay', loc='left')
    axes[row, 1].set_title(period.title() + ': restored tributary contribution', loc='left')
axes[0, 0].legend(frameon=False, fontsize=8)
fig.suptitle('Restoring omitted Bear River flow\nHistorical geometry; input-driven comparison, not observed mouth-flow skill', fontsize=13)
fig.savefig(root / 'comparison.png', dpi=150)
plt.close(fig)
