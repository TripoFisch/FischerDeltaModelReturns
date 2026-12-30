"""Sensitivity only. No flagged reading changes the original model or score."""
import csv
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from check import CONFIG, DAY, sha, score, UNITS
from finite import PAIRS, delta, oq
from prior import ARCHIVE, read, setup, support, ssc_from_turbidity


def recover(directory, archive, original):
    from datetime import datetime

    if sha(archive) != ARCHIVE or directory.name != "11-02":
        raise ValueError("unexpected evaluation")
    origin = int(datetime.fromisoformat("2026-11-02T08:00:00+00:00").timestamp())
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    depths = {k: read(db, "usgs", "11455780", "suspended_sediment_" + k, "mg/L",
                      origin - 7*DAY, origin + 14*DAY) for k in ("upper", "lower")}
    gate, history, targets = support(*depths.values(), origin)
    if not gate["available"]:
        raise ValueError("unavailable origin")
    receipt = json.loads((directory / "receipt.json").read_bytes())
    _, _, _, network = setup(directory, receipt, history, depths, origin)
    g, w, channels, z, cfg, forcing, clock, stop, node = network
    times = clock[clock % oq.STEP == 0]
    geom = oq.surface_exchange.sections(channels, z, w)
    prepared = oq.forcing(forcing, cfg, "ssc", g, clock)
    layer, _ = oq.carry("ssc", g, w, times, geom, prepared, first=1)
    pairs = {}
    for spec in delta.load(CONFIG.parent)["sediment_checks"]:
        site = spec["site"]
        if "full" not in original[site]:
            continue
        key = spec["parameter"]
        data = read(db, spec["source"], site, key, UNITS[key], origin - 90000, origin + 14*DAY)
        t = np.array([i for i in data if i > origin and data[i] <= 4000])
        prev = [v for i, v in data.items() if i <= origin and v <= 4000]
        a, b = spec["relation"]["a"], spec["relation"]["b"]
        obs = np.array([ssc_from_turbidity(data[i], a, b) for i in t])
        held = np.full_like(obs, ssc_from_turbidity(prev[-1], a, b))
        col = g.channel_ids.index(spec["channel"])
        x = layer.channels[np.searchsorted(times, t), col]
        if score(x, obs) != original[site]["full"]["control"] or score(held, obs) != original[site]["full"]["held"]:
            raise ValueError("mismatched original comparison")
        pairs[site] = t, obs, held, x
    db.close()
    return pairs


def isolated(t, y, multiple):
    left, mid, right = y[:-2], y[1:-1], y[2:]
    cadence = np.diff(t)
    regular = (cadence[:-1] == cadence[1:]) & np.isin(cadence[1:], [900, 3600])
    d = mid - .5 * (left + right)
    mask = np.zeros(len(y), bool)
    if regular.any():
        spread = 1.4826 * np.median(abs(d[regular] - np.median(d[regular])))
        mask[1:-1] = (regular & (abs(d) > max(1., multiple * spread))
                      & (abs(left-right) <= .25 * abs(d)) & ((mid-left)*(mid-right) > 0))
    return mask


def impact(t, y, held, x):
    err = (x-y)**2
    top = int(err.argmax())

    def stats(mask):
        return dict(count=int(mask.sum()), model=score(x[mask], y[mask]), held=score(held[mask], y[mask]))

    context = [dict(t=int(t[i]), observed=float(y[i]), held=float(held[i]), model=float(x[i]))
               for i in range(max(0, top-1), min(len(x), top+2))]
    sensitivity = {}
    for multiple in (3, 6, 12):
        flags = isolated(t, y, multiple)
        sensitivity[str(multiple)] = dict(flagged=int(flags.sum()), peak_flagged=bool(flags[top]),
                                          sensitivity=stats(~flags))
    return dict(peak_time=int(t[top]), peak_share=float(err[top]/err.sum()) if err.sum() else 0.,
                context=context, original=stats(np.ones(len(t), bool)), without_peak=stats(np.arange(len(t)) != top),
                other=sensitivity)


def main(directory, archive, scratch):
    if sha(scratch / "pairs.csv") != PAIRS:
        raise ValueError("pair identity")
    with (scratch / "pairs.csv").open() as f:
        rows = list(csv.DictReader(f))
    pairs = {}
    for site in sorted({r["site"] for r in rows}):
        subset = [r for r in rows if r["site"] == site]
        pairs[site] = tuple(np.array([float(r[k]) for r in subset]) for k in ("t", "observed", "held", "baseline"))
    prev = json.loads((scratch / "11-02.json").read_bytes())["interior"]["scores"]
    earlier = recover(directory, archive, prev)
    results = {}
    for origin, cases in (("11-02", earlier), ("11-19", pairs)):
        results[origin] = {}
        for key, data in cases.items():
            r = impact(*data)
            print(origin, key, r["peak_share"], r["other"]["6"]["flagged"], r["other"]["6"]["peak_flagged"],
                  r["original"]["model"]["rmse"], r["without_peak"]["model"]["rmse"])
            results[origin][key] = r
    (scratch / "pulse.json").write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
