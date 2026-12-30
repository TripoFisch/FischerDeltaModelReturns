"""Inspect only the temperature weather drivers for the six open replay windows."""
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

from fdmr_adapters import noaa_weather as nw
from fdmr_runner import delta


def utc(issue):
    try:
        tag = datetime.fromisoformat(issue)
        if tag.tzinfo is not None:
            return int(tag.timestamp())
    except (TypeError, ValueError):
        pass
    return None


def counts(database, config):
    by_day = json.loads((Path(__file__).resolve().parents[1] / 'delta_quality_paths_20261230/wired.json').read_bytes())
    fc = config["forecast"]
    site = f"{fc['office']}/{fc['x']},{fc['y']}"
    conn = sqlite3.connect(database.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    summary = {}
    for d, record in by_day.items():
        start = record['origin']
        summary[d] = {}
        for key in delta.WEATHER:
            rows = [(t, utc(issue), fetch) for t, issue, fetch in conn.execute(
                """SELECT o.t, o.qualifier, o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id
                   WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=?
                   AND o.value IS NOT NULL ORDER BY o.t""",
                (nw.NWS_FORECAST, site, key, start, start + 14 * 86400))]
            valid = [t for t, issue, fetched in rows if issue and issue <= start and fetched and fetched <= start]
            summary[d][key] = dict(rows=len(rows), eligible=len(valid),
                                   latest_h=(max(valid) - start)/3600 if valid else None,
                                   issued=sum(bool(issue and issue <= start) for _, issue, _ in rows),
                                   identifiable=sum(issue is not None for _, issue, _ in rows))
    conn.close()
    return summary


def probe(last):
    now = 8 * 86400
    cfg = dict(stations=[dict(nws='site')], forecast=dict(office='MTR', x=116, y=114))

    def values(src, station, key, start, end, present=False):
        if src == nw.NWS_FORECAST:
            if key != 'air_temperature' or last is None:
                return []
            return [SimpleNamespace(t=now+step*900, value=5.+step) for step in range(-6, last+1)]
        value = {'air_pressure': 1013., 'wind_speed': 2., 'cloud_cover': .5,
                 'dew_point': 10., 'air_temperature': 16.}[key]
        return [SimpleNamespace(t=t, value=value) for t in range(0, now-3600+1, 900)]
    support = {}
    weather, methods = delta.weather(SimpleNamespace(values=values), cfg, 0, 10*96+1, now, True, support=support)
    return dict(reported_forecast=support['air_temperature']['forecast'],
                coverage=methods['air_temperature'], first_full_day=weather['air_temperature'][-96:])


if __name__ == '__main__':
    cfg = delta.load(Path('regions/sf-bay-delta'))['temperature']
    result = {name: counts(Path(file), cfg) for name, file in zip(['issue','backfill'], sys.argv[1:], strict=True)}
    result['probe'] = {str(k): probe(k) for k in (None, -1, 0, 1, 24)}
    print(json.dumps(result, indent=2, allow_nan=False))
