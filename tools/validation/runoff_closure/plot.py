"""Show the physical cost of joining independently initialized monthly windows."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import matplotlib.dates as dates
import matplotlib.pyplot as plt
import numpy as np


def draw(results_path, arrays_path, previous_arrays_path, output):
    result = json.loads(results_path.read_bytes())
    arrays, previous = np.load(arrays_path), np.load(previous_arrays_path)
    names = ['january2026', 'february2026']
    times = np.concatenate([arrays[name + '__time'] for name in names])
    date = lambda values: [datetime.fromtimestamp(float(t), timezone.utc) for t in values]
    series = {key: np.concatenate([arrays[name + '__' + key] for name in names]) for key in
        ['observed', 'static_storage', 'drain_representative_return_k095_cn', 'continuous_return_first_origin']}
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={'height_ratios': [1.45, 1]})
    labels = {'observed': ('Observed, complete 24-hour days', '#111111'),
        'static_storage': ('Earlier static-soil comparator', '#999999'),
        'drain_representative_return_k095_cn': ('Earlier independent monthly initialization', '#d68732'),
        'continuous_return_first_origin': ('Carried January groundwater state', '#277da1')}
    # Equal24-hour bins at07Z; missing observed hours break the daily line.
    daily_time = times[::24] + 12 * 3600
    for key, values in series.items():
        daily = values.reshape(-1, 24).mean(axis=1)
        label, color = labels[key]
        axes[0].plot(date(daily_time), daily, label=label, color=color,
                     linewidth=2 if key in ('observed', 'continuous_return_first_origin') else 1.4)
    axes[0].set_ylabel('Daily mean discharge (m³/s)')
    axes[0].set_title('Conserving groundwater state exposes excess delayed return', loc='left', fontweight='bold')
    axes[0].legend(loc='upper left', fontsize=9, frameon=False)
    winter = result['continuous_series']['winter2026']
    origin = winter['first_origin']
    idx = (origin - winter['spin_start']) // 3600
    carried = arrays['winter2026__continuous_return_first_origin_groundwater_mm'][idx:]
    axes[1].plot(date(times + 3600), carried, color='#277da1', linewidth=2, label='Continuous groundwater store')
    for name in names:
        t = arrays[name + '__time']
        g = previous[name + '__groundwater_k095_stored_mm']
        axes[1].plot(date(t + 3600), g, color='#d68732', linewidth=1.5,
                     label='Independent monthly store' if name == names[0] else None)
    boundary = result['windows']['february2026']['start']
    axes[1].axvline(date([boundary])[0], color='#777777', linestyle=':', linewidth=1)
    axes[1].annotate('Independent February initialization\ncontains 10.23 million m³ less modeled water',
        xy=(date([boundary])[0], 14.74), xytext=(date([boundary + 2 * 86400])[0], 33),
        fontsize=9, arrowprops={'arrowstyle': '->', 'color': '#555555'})
    axes[1].set_ylabel('Groundwater store\n(catchment-equivalent mm)')
    axes[1].set_xlabel('2026 date, UTC; weather-day boundaries 07Z')
    axes[1].legend(loc='upper left', frameon=False, fontsize=9)
    for axis in axes:
        axis.grid(axis='y', alpha=.2)
        axis.spines[['top', 'right']].set_visible(False)
    axes[1].xaxis.set_major_locator(dates.WeekdayLocator(interval=1))
    axes[1].xaxis.set_major_formatter(dates.DateFormatter('%b %d', tz=timezone.utc))
    fig.text(.09, .015,
        'Known daily weather, reused events; not issued forecasts. February volume: 45.00 vs 29.52 million m³ observed.\n'
        'Earlier monthly studies were explicitly independent. No reservoir correction or production change is applied.',
        fontsize=9, color='#444444')
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(output, dpi=160)
    plt.close(fig)
    arrays.close()
    previous.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('results', 'arrays', 'previous_arrays', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    draw(args.results, args.arrays, args.previous_arrays, args.output)
