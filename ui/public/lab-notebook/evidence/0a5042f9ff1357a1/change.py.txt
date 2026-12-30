"""A common daily temperature comparison. Never evaluate before calculating the anchors."""

import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

import numpy as np
import bands
from bands import KEYS, SITES, digest, ARCHIVE, readings, CONTROL

NAMES = ("hold", "eligible", "cycle", "change", "memory")


def forecast(prior, origin, projected, response):
    assert prior and max(prior) <= origin and min(prior) > origin - 25 * 3600
    hour = {t: (origin - t) // 3600 for t in prior}
    if len(prior) < 80 or len(set(hour.values())) < 20 or origin - max(prior) > 7200:
        return None
    means = [
        np.mean([prior[t][0] for t in prior if hour[t] == h])
        for h in sorted(set(hour.values()))
    ]
    anchor = np.mean(means)
    first = float(projected[:100].mean())
    correction = anchor - first
    return np.column_stack(
        (
            np.full(len(projected), prior[max(prior)][0]),
            projected,
            np.full(len(projected), anchor),
            projected + correction,
            projected + response * correction,
        )
    )


def run(key, root, db, case):
    origin = case["meta"]["issue"]
    end = int(origin + case["meta"]["supported_h"] * 3600)
    rows, eligible = [], []
    with (
        np.load(root / "travelsky" / (key + ".npz")) as t,
        np.load(root / "tags" / (key + ".npz")) as p,
    ):
        clock = t["times"]
        assert tuple(t["sites"]) == tuple(p["sites"]) == tuple(SITES)
        np.testing.assert_array_equal(clock, p["times"])
        np.testing.assert_array_equal(clock[:100], origin + 900 * np.arange(1, 101))
        for j, site in enumerate(SITES):
            if "hold" not in case["metrics"]["all"].get(site, {}):
                continue
            prior = readings(db, site, origin - 25 * 3600 + 1, origin)
            model = forecast(
                prior,
                origin,
                t["eligible"][:, j].astype(float),
                (p["plus"][:, j] - p["minus"][:, j]) / 2,
            )
            if model is None:
                continue
            assert np.isfinite(model).all()
            obs = readings(db, site, origin + 1, end)
            stamps = np.array(sorted(obs))
            at = np.searchsorted(clock, stamps)
            np.testing.assert_array_equal(clock[at], stamps)
            matched = np.column_stack(([obs[s][0] for s in stamps], model[at]))
            data = bands.daily(stamps - origin, matched)
            eligible.append(dict(site=site, history=len(prior), days=len(data)))
            rows.extend((key, site, day, h, q, value) for day, h, q, value in data)
    return rows, eligible


def study(root, archive):
    assert digest(archive) == ARCHIVE
    previous = json.loads((Path(__file__).parent / "bands.json").read_bytes())
    cases = json.loads(CONTROL.read_bytes())["issues"]
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    results = {k: run(k, root, db, cases[k]) for k in KEYS}
    db.close()
    data = [r for row, _ in results.values() for r in row]
    assert data

    def metrics(rows):
        with patch.object(bands, "METHODS", NAMES):
            return bands.measures(rows, previous["bands"])

    out = dict(
        coverage={k: v for k, (_, v) in results.items()},
        all=metrics(data),
        by_start={k: metrics(v) for k, (v, _) in results.items()},
    )
    for name, lo, hi in [
        ("week_one", 1, 7),
        ("week_two", 8, 14),
        ("partial_day_14", 14, 14),
    ]:
        out[name] = metrics([r for r in data if lo <= r[2] <= hi])
    if out["all"]["days"] == previous["all"]["days"]:
        for m in NAMES[:2]:
            np.testing.assert_allclose(
                out["all"]["daily_rms_C"][m],
                previous["all"]["daily_rms_C"][m],
                atol=1.0e-10,
            )
    out["checks"] = {}
    for reference in NAMES[:2]:

        def gain(o):
            return o["daily_rms_C"][reference] - o["daily_rms_C"]["memory"]

        wins = sum(gain(v) > 0 for v in out["by_start"].values())
        omit = {k: gain(metrics([r for r in data if r[0] != k])) for k in KEYS}
        maximum = max(
            out[w]["daily_rms_C"]["memory"] / out[w]["daily_rms_C"][reference]
            for w in ("week_one", "week_two")
        )
        flag = True
        for sp in previous["bands"]:
            b = out["all"][sp]["all"]
            s = b["methods"]
            flag &= (
                b["enough"]
                and s["memory"]["balanced_error"] < s[reference]["balanced_error"]
            )
        out["checks"][reference] = dict(
            wins=wins,
            omissions=omit,
            worst_week=maximum,
            range_pass=flag,
            passed=flag
            and gain(out["all"]) > 0
            and wins >= 5
            and min(omit.values()) > 0
            and maximum <= 1.05,
        )
    return out


if __name__ == "__main__":
    print(json.dumps(study(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
