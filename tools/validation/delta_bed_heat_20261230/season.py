"""Check coverage without moving an issue. Capture only the additional supported open date."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from unittest.mock import patch

import h5py
from fdmr_plugins.dsm2 import output
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta
import catalog
import prepare
import boundaries


def origin(day):
    if day != '09-18':
        raise ValueError('only the registered additional date is supported by this extraction')
    return int(datetime.fromisoformat('2026-09-18T08:00:00+00:00').timestamp())


def prepare_window(root, dest):
    folder = dest.parent
    base = root / '20261119T1200Z-asof'
    with h5py.File(output.tidefile(base), 'r') as h:
        key = h['hydro/data/channel flow']
        start = tidefile_start(key.attrs['start_time'][0])
        stop = start + int(interval_s(key.attrs['interval'][0])) * (len(key) - 1)
    dates = ['2025-12-15'] + [f'2026-{n:02d}-15' for n in range(1, 8)] + ['2026-09-18']
    windows = {}
    for date in dates:
        issue = int(datetime.fromisoformat(date + 'T08:00:00+00:00').timestamp())
        windows[date] = (start <= issue - 7*86400 and issue + 14*86400 <= stop)
    meta = dict(hydraulic_start=datetime.fromtimestamp(start, timezone.utc).isoformat(),
                hydraulic_end=datetime.fromtimestamp(stop, timezone.utc).isoformat(), windows=windows)
    (folder / 'availability.json').write_text(json.dumps(meta, indent=2) + '\n')
    assert [k for k, v in windows.items() if v] == ['2026-09-18']
    db = root / 'gauges.sqlite'
    with patch.object(prepare, 'issue', origin):
        prepare.prepare(db, folder, '09-18')
    data = json.loads((folder / oq.INPUT).read_bytes())
    assert data['temperature']
    support = {}
    cfg = delta.load(Path('regions/sf-bay-delta'))
    boundaries.ISSUE = origin('09-18')
    wx, _ = delta.weather(boundaries.Archive(db), cfg['temperature'], data['start'],
                          len(data['weather']['air_temperature']), data['issue'], False, support=support)
    assert wx == data['weather']
    data['weather_support'] = support
    assert oq.weekly_weather(data, lambda x: x) is not None
    oq.write_inputs(folder, data['start'], data['issue'], wx, data['temperature'], None, weather_support=support)
    with patch.object(catalog, 'issue', origin):
        catalog.prepare(root, dest, '09-18')


if __name__ == '__main__':
    prepare_window(*map(Path, sys.argv[1:]))
