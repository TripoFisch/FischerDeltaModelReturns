"""Strict hour coincidence sensitivity. Retain all original quality masks."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from density import (
    ARCHIVE,
    CONDUCT,
    KEYS,
    PREVIOUS,
    SITES,
    SOURCE,
    THERMAL,
    baseline,
    connect,
    digest,
    get,
    load,
    match,
    readings,
    registry,
)
from fdmr_plugins.salinity import from_conductance


def prepare(db, t, station, i, models, issue, eligible):
    hours = np.flatnonzero(t % 3600 == 0)
    assert t[hours[0]] == issue + 3600 and (np.diff(t[hours]) == 3600).all()
    temp, _ = get(db, station, THERMAL, t[0], t[-1])
    ec, _ = get(db, station, CONDUCT, t[0], t[-1])
    paired = set(temp) & set(ec)
    points = [k for k in hours if t[k] in paired]
    info = {
        "hours": len(hours),
        "paired": len(points),
        "full_blocks": len(hours) // 25,
        "tail": len(hours) % 25,
        "eligible": eligible,
        "blocks": 0,
    }
    rows = []
    if not eligible:
        return info, rows
    hist = readings(db, station, issue - 90000, issue)
    held = hist[max(hist)][0]
    for j in range(0, len(hours) - 24, 25):
        ix = [k for k in range(j, j + 25) if t[hours[k]] in paired]
        if len(ix) < 20 or max(np.diff([j - 1, *ix, j + 25])) > 3:
            continue
        info["blocks"] += 1
        ticks = hours[ix]
        salt = from_conductance([ec[t[k]] for k in ticks])
        z = np.array([temp[t[k]] for k in ticks])
        est = {p: models[p][ticks, i] for p in ("base", "pair")}
        for rank in (10, 5):
            v = match(salt, z, est, held, rank)
            if v:
                rows.append({"block": j // 25, "fraction": rank, **v})
    return info, rows


def run():
    path = Path(os.environ["REF"])
    assert digest(path) == ARCHIVE
    previous = load(PREVIOUS)
    counts = []
    data = []
    with closing(connect(path)) as db:
        for d in KEYS:
            _, a, meta = baseline(d, Path(os.environ["X"]))
            t = a["times"][: 4 * int(meta["supported_h"])]
            for i, s in enumerate(SITES):
                eligible = s in previous["issues"][d]["metrics"]["all"]
                info, rows = prepare(db, t, s, i, a, meta["issue"], eligible)
                counts.append({"date": d, "station": s, **info})
                data.extend({"date": d, "station": s, **row} for row in rows)
    out = {
        "archive": ARCHIVE,
        "registry": digest(SOURCE),
        "channels": registry(),
        "coverage": counts,
        "rows": data,
    }
    (Path(os.environ["U"]) / "hourly.json").write_text(
        json.dumps(out, allow_nan=False) + "\n"
    )
    print(len(data))


if __name__ == "__main__":
    run()
