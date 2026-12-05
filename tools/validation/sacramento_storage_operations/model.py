"""Daily-source allocation bounds without inventing a return-flow hydrograph."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from itertools import pairwise
from math import fsum, isfinite

CFS = 0.028316846592
DAY = 86400
PST = timezone(timedelta(hours=-8))


def daily_series(rows, station):
    values, conflicts, flags = {}, set(), Counter()
    for row in rows:
        if (row.get('stationId') != station or row.get('SENSOR_NUM') != 41
                or row.get('durCode') != 'D' or row.get('units') != 'CFS'):
            raise ValueError('Expected station, daily mean sensor41 and CFS')
        stamp = datetime.strptime(row['date'], '%Y-%m-%d %H:%M')
        if stamp.hour or stamp.minute:
            raise ValueError('Daily label must be midnight; do not guess its represented interval')
        t = int(stamp.replace(tzinfo=PST).timestamp())
        flag = row.get('dataFlag')
        flags[str(flag)] += 1
        try:
            q = float(row['value'])
        except (TypeError, ValueError, KeyError):
            q = float('nan')
        clean = flag is None or flag == [] or isinstance(flag, str) and not flag.strip()
        value = q * CFS * DAY if clean and isfinite(q) and q >= 0 else None
        if t in values and values[t] != value:
            conflicts.add(t)
        values[t] = value
    for t in conflicts:
        values[t] = None
    return values, {'rows': len(rows), 'unique_days': len(values),
                    'valid_days': sum(v is not None for v in values.values()),
                    'conflicting_days': len(conflicts), 'flags': dict(flags)}


def validate_intervals(intervals):
    pairs = [(float(a), float(b)) for a, b in intervals]
    if any(not isfinite(a) or not isfinite(b) or b <= a for a, b in pairs):
        raise ValueError('Finite increasing intervals required')
    if any(a < previous[1] for previous, (a, _) in pairwise(pairs)):
        raise ValueError('Ordered nonoverlapping intervals required')
    return pairs


def allocate(daily_volumes, intervals, shift_days=0):
    """Sharp allocation bounds conditional on valid nonnegative daily means.

    Returns known-day amounts separately; any missing touched day blocks total
    bounds. Timestamp shifts describe source-day labeling, not water travel.
    """
    if shift_days not in (-1, 0, 1):
        raise ValueError('Keep the three frozen source-day cases')
    intervals = validate_intervals(intervals)
    if any(not isfinite(t) or (t - 8*3600) % DAY for t in daily_volumes):
        raise ValueError('Source labels must align to fixed-PST midnight')
    if any(v is not None and (not isfinite(v) or v < 0) for v in daily_volumes.values()):
        raise ValueError('Nonnegative finite daily volume or explicit missing required')
    touched = {}
    for a, b in intervals:
        day = ((a - 8*3600) // DAY) * DAY + 8*3600
        while day < b:
            duration = max(0., min(b, day+DAY)-max(a, day))
            touched[day] = touched.get(day, 0.) + duration
            day += DAY
    rows = []
    for day, seconds in sorted(touched.items()):
        if not 0 < seconds <= DAY:
            raise ValueError('Invalid daily mask coverage')
        label = day - shift_days*DAY
        volume = daily_volumes.get(label)
        rows.append({'represented_day_start_utc_seconds': day, 'source_label_utc_seconds': label,
                     'covered_seconds': seconds, 'daily_volume_m3': volume,
                     'lower_m3': volume if volume is not None and seconds == DAY else 0. if volume is not None else None,
                     'upper_m3': volume,
                     'uniform_m3': volume*seconds/DAY if volume is not None else None})
    known = [r for r in rows if r['daily_volume_m3'] is not None]
    complete = len(known) == len(rows) and bool(rows)
    totals = {key: fsum(r[key] for r in known) for key in ('lower_m3', 'upper_m3', 'uniform_m3')}
    return {'source_day_shift': shift_days, 'complete': complete, 'touched_days': len(rows),
            'missing_days': len(rows)-len(known), 'covered_hours': fsum(b-a for a,b in intervals)/3600,
            'valid_day_covered_hours': fsum(r['covered_seconds'] for r in known)/3600,
            'totals': totals if complete else None, 'known_day_totals_only': totals, 'days': rows}


def capacity(daily, intervals, shifts=(-1, 0, 1)):
    cases = {str(shift): {name: allocate(values, intervals, shift) for name, values in daily.items()}
             for shift in shifts}
    joint = {}
    for shift, sources in cases.items():
        complete = bool(sources) and all(r['complete'] for r in sources.values())
        joint[shift] = {'complete': complete, 'totals': {
            key: fsum(r['totals'][key] for r in sources.values())
            for key in ('lower_m3', 'upper_m3', 'uniform_m3')} if complete else None}
    supported = all(r['complete'] for r in joint.values()) and bool(joint)
    return {'sources': cases, 'joint_cases': joint,
            'all_clock_cases_supported': supported,
            'source_allocation_envelope_m3': {
                'minimum': min(r['totals']['lower_m3'] for r in joint.values()),
                'maximum': max(r['totals']['upper_m3'] for r in joint.values())} if supported else None,
            'below_bsl_delivery_minimum_m3': 0., 'below_bsl_delivery_measured': False,
            'meaning': 'Source availability only. Unknown destination, losses, overlap with BSL, storage and transit prevent adding this to the river ledger.'}
