"""Frozen atmospheric forecasts and local pre-issue cycle, then independent verification."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from energybias import (
    ARCHIVE,
    CODES,
    CONFIG,
    SEASON,
    U,
    archive,
    connect,
    fingerprint,
    match,
    measurements,
    stamp,
    stations,
)
from records import load

MODES = ("regional", "advection", "difference")
METHODS = ("old", "raw", "site", *MODES)
BANDS = {"day_one": (0, 24), "early": (24, 168), "late": (168, 336), "all": (0, 336)}


def local(day):
    w, x = Path(os.environ["W"]), Path(os.environ["X"])
    src = (
        x / "season/09-18"
        if day == "09-18"
        else (w if day == "11-19" else w / day) / "wired"
    ) / "operated-quality.json"
    row = SEASON["runs"][day]
    assert stamp(src) == row["packet"]
    forecast = load(src)
    assert forecast["issue"] == row["issue"]
    cut = (row["issue"] - forecast["start"]) // 900 + 1
    prior = np.array(forecast["weather"]["air_temperature"][cut - 672 : cut])
    assert len(prior) == 672 and np.isfinite(prior).all()
    return prior


def curves(day):
    f = archive(day)
    ref = SEASON["runs"][day]
    assert fingerprint(f) == ref["fields_sha256"]
    assert tuple(CODES) == ("KSAC", "KSCK", "KSUU", "SFXC1")
    t = f["times"]
    origin = ref["issue"]
    age = t - origin
    assert (
        len(t) == 112
        and min(age) > 0
        and max(age) <= 336 * 3600
        and np.all(np.diff(age) == 10800)
    )
    old = f["air_temperature_L"]
    raw = f["air_temperature_center"]
    site = f["air_temperature_site"]
    np.testing.assert_array_equal(site[:, 2], site[:, 3])
    before = local(day)

    def join(a):
        return a + (before[-1] - a[0]) * np.maximum(1 - age / 86400, 0)

    np.testing.assert_allclose(join(raw[:, 0]), old[:, 0], rtol=0, atol=1e-10)
    unique = site[:, :3]
    regional = unique.mean(axis=1)
    alpha = f["alpha"]
    assert min(alpha) >= 0 and max(alpha) <= 1
    incoming = alpha * site[:, 2] + (1 - alpha) * site[:, :2].mean(axis=1)
    previous = before.reshape(7, 96).mean(axis=0)[(age // 900 - 1) % 96]
    diff = previous.copy()
    diff[8:] += regional[8:] - regional[:-8]
    data = {"old": old, "raw": raw, "site": site}
    for k, v in zip(MODES, (join(regional), join(incoming), diff), strict=True):
        data[k] = np.tile(v[:, None], (1, 4))
    return origin, t, data


def summarize(z, forecasts):
    take = np.isfinite(z)
    scored = {}
    for k, fc in forecasts.items():
        e = fc - z
        values = []
        for j in range(4):
            x = e[take[:, j], j]
            values.append(
                [len(x), float(np.sqrt(np.mean(x * x)))]
                if len(x) * 2 >= len(e)
                else [len(x), None]
            )
        scored[k] = values
    return scored


def verify(day, prior, db):
    issue, t, fc = prior
    maximum = issue + (332 if day == "11-19" else 334) * 3600
    yes = t <= maximum
    times = t[yes]
    model = {k: v[yes] for k, v in fc.items()}
    readings = [
        measurements(db, stations()[s], "air_temperature", issue, maximum)[0]
        for s in CODES
    ]
    forecast = {
        "issue": issue,
        "source": SEASON["runs"][day]["fields_sha256"],
        "times": len(times),
        "prediction": fingerprint(fc),
        "match": {},
    }
    for width in (1800, 900):
        observed = np.column_stack([match(r, times, width)[0] for r in readings])
        leads = (times - issue) / 3600
        summary = {}
        for b, (lo, hi) in BANDS.items():
            eligible = (leads > lo) & (leads <= hi)
            summary[b] = summarize(
                observed[eligible], {k: v[eligible] for k, v in model.items()}
            )
        days = {}
        for i in range(14):
            valid = (
                (np.isfinite(observed).sum(axis=1) >= 2)
                & (leads > 24 * i)
                & (leads <= 24 * (i + 1))
            )
            if valid.sum() < 4:
                continue
            days[str(i + 1)] = {
                k: float(np.mean(np.nanmean(y[valid] - observed[valid], axis=1)))
                for k, y in model.items()
            }
        forecast["match"][str(width)] = {"bands": summary, "days": days}
    return forecast


def run():
    db = Path(os.environ["REF"])
    assert stamp(db) == ARCHIVE and stamp(CONFIG) == SEASON["config_sha256"]
    before = {d: curves(d) for d in SEASON["runs"]}
    with closing(connect(db)) as connection:
        raw = {day: verify(day, v, connection) for day, v in before.items()}
    (U / "aircells.json").write_text(
        json.dumps(raw, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
