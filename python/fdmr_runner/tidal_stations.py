"""Read water at the signed forecast clock and the solver's actual gauge section.

A channel mean can differ from the value where the instrument is mounted.
Never substitute one silently when a station file is missing.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

STEP = 900
DAY = 86400
FILE = "tidal/station-levels.json"


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def write(folder: Path, entry: dict, gauges, channels, locations, datum, results, origin: int) -> None:
    """Publish raw model values only. Omit all station observations."""
    if not gauges:
        return
    times = results["times"]
    future = [i for i, t in enumerate(times) if t > origin]
    n = len(future)
    _require(0 < n <= 15 * DAY // STEP, "invalid station horizon")
    _require(all(times[i] == origin + j * STEP for j, i in enumerate(future, 1)), "station clock gap")
    rows = {}
    for g in gauges:
        _require(g.site not in rows and g.site in locations, "missing or duplicate gauge")
        ci, section = locations[g.site]
        _require(g.channel == channels[ci]["id"] and section == g.section and
                 g.datum == datum and g.measure == "level", "station mapping changed")
        v = results["stations"][g.site]
        _require(len(v) == len(times), "station length")
        rows[g.site] = dict(channel=g.channel, section=g.section, source=g.source,
                            metres=[float(v[i]) if math.isfinite(v[i]) else None for i in future])
    doc = dict(schema=1, datum=datum, now=entry["now"], origin=origin, step=STEP, count=n, series=rows)
    raw = json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    (folder / FILE).write_bytes(raw)
    entry["station_levels"] = dict(path=FILE, sha256=hashlib.sha256(raw).hexdigest())


def read(folder: Path, entry: dict, gauges, cutoff: int, origin: int) -> dict:
    receipt = entry.get("station_levels")
    if receipt is None:
        return {}  # old publication without the section fields
    _require(receipt["path"] == FILE, "invalid station file")
    path = folder / FILE
    _require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 8 * 2**20, "missing station file")
    raw = path.read_bytes()
    _require(hashlib.sha256(raw).hexdigest() == receipt["sha256"], "changed station file")
    obj = json.loads(raw)
    n = obj["count"]
    _require(obj["schema"] == 1 and obj["step"] == STEP and obj["origin"] == origin and
             origin % STEP == 0 and obj["now"] == entry["now"] and type(n) is int and
             0 < n <= 15 * DAY // STEP, "wrong forecast clock")
    result = {}
    for g in gauges:
        row = obj["series"].get(g.site)
        if row is None:
            continue
        data = row["metres"]
        _require((row["channel"], row["section"], row["source"], obj["datum"]) ==
                 (g.channel, g.section, g.source, g.datum), "changed station identity")
        _require(len(data) == n and all(v is None or (type(v) in (float, int) and math.isfinite(v))
                                       for v in data), "bad station values")
        result[g.site] = [[origin + i*STEP, v] for i, v in enumerate(data, 1)
                          if v is not None and cutoff < origin + i*STEP <= cutoff + 14*DAY]
    return result
