"""One-off recovery of two issued fields with a proven 14/15-minute mismatch.

No forecasts are generated. Validate each old daily header against the
original step count, solver start, and the next day's actual first sample.
Use only the first six hours, with both brackets strictly after release.
Keep these diagnostics entirely separate from correctly timestamped scores.
"""

import json
import math
from datetime import datetime, timezone

import fdmr_py
import numpy as np
from fdmr_runner import tidal_scores as ts

CASES = {"humboldt-bay": "20261226T1645Z.r2", "bosporus": "20261226T1700Z"}


def capture(db, data, region, gauges, folder):
    if region not in CASES:
        return ts.capture(db, data, region, gauges, folder)
    if folder.name != CASES[region]:
        return False
    index = json.loads((folder / "index.json").read_bytes())
    if (
        index["region"] != region
        or index["cycle"] != folder.name
        or any(k in index for k in ("whatif", "trial", "hindcast"))
    ):
        raise ValueError("unexpected archive")
    published = ts.receipt(data / "store/ledger" / (region + ".sqlite"), index)
    if not published:
        raise ValueError("receipt did not match")
    entry = next(r for r in index["reaches"] if r["id"] == "tidal")
    run = entry["run"]
    start = ts.ledger.stamp(run["from"])
    dt = run["dt_s"]
    clock = max(ts.ledger.stamp(index["now"]), ts.ledger.stamp(entry["now"]), published)
    day0 = clock // ts.DAY * ts.DAY
    if (
        dt != 120
        or entry["time"]["step_s"] != 900
        or start % ts.DAY
        or (clock + 6 * ts.HOUR) >= start + run["steps"] * dt
    ):
        raise ValueError("unexpected solver clock")
    stride = (900 // dt) * dt
    names = [
        el["name"]
        for el in json.loads((folder / "geometry/tidal.json").read_bytes())["elements"]
    ]
    columns = [names.index(g.channel) for g in gauges]
    times = []
    levels = []
    for day in (day0 - ts.DAY, day0, day0 + ts.DAY):
        filename = datetime.fromtimestamp(day, timezone.utc).strftime("%Y-%m-%d.fdf")
        _, _, n, _, count, t0, step, fields = fdmr_py.read_field_file(
            str(folder / "tidal" / filename)
        )
        expected = np.arange(
            start + math.ceil((day - start) / stride) * stride, day + ts.DAY, stride
        )
        if (
            step != 900
            or n != len(names)
            or t0 != expected[0]
            or count != len(expected)
            or count not in (102, 103)
        ):
            raise ValueError("unverified field cadence")
        data_level = next(values for key, _, values in fields if key == "level")
        times.extend(expected.tolist())
        levels.extend(np.array(data_level).reshape(count, n)[:, columns])
    if not np.all(np.diff(times) == stride) or not np.isfinite(levels).all():
        raise ValueError("gaps in original predictions")
    after = np.searchsorted(times, clock, side="right")
    targets = list(
        range(math.ceil(times[after] / 900) * 900, published + 6 * ts.HOUR, 900)
    )
    predictions = {}
    for gauge, column in zip(gauges, np.array(levels).T):
        vals = np.interp(targets, times[after:], column[after:])
        predictions[gauge.site] = list(zip(targets, vals.tolist()))
    version = {"release": index["release"], **index["model_version"]}
    with db:
        db.execute(
            "INSERT OR IGNORE INTO issues VALUES (?,?,?,?,?,?,?)",
            (
                index["publication_token"],
                folder.name,
                published,
                clock,
                "recovered",
                json.dumps(version),
                json.dumps(predictions, allow_nan=False),
            ),
        )
    return True
