"""Forecast changes applied at a thermometer, independently scored on the native clock."""

from pathlib import Path
import json
from statistics import mean
import sqlite3
import sys
import numpy as np
from memory import ARCHIVE, digest, SITES, readings
from trace_heat import KEYS
from change import forecast
from sky import CONTROL
from evaluate import metric

MODES = ("base", "hold", "eligible", "change", "omit_pair", "one_day")
WINDOWS = dict(
    all=(0, 336),
    day_one=(0, 24),
    days_two_seven=(24, 168),
    week_two=(168, 336),
    partial_last=(312, 336),
)


def make(prior, origin, pred, duration=25):
    hourly = []
    for i in range(duration):
        vals = [
            v[0]
            for stamp, v in prior.items()
            if i * 3600 <= origin - stamp < (i + 1) * 3600
        ]
        if vals:
            hourly.append(mean(vals))
    assert len(hourly) >= 20
    return pred + mean(hourly) - pred[: duration * 4].mean()


def check(key, root, db, control):
    origin = control["meta"]["issue"]
    end = int(origin + control["meta"]["supported_h"] * 3600)
    rows = {period: {} for period in WINDOWS}
    with (
        np.load(root / "switch" / (key + ".npz")) as a,
        np.load(root / "travelsky" / (key + ".npz")) as b,
    ):
        t = b["times"]
        np.testing.assert_array_equal(t, a["times"])
        assert tuple(a["sites"]) == tuple(b["sites"]) == tuple(SITES)
        np.testing.assert_array_equal(t[:100], origin + np.arange(1, 101) * 900)
        for j, s in enumerate(SITES):
            result = control["metrics"]["all"].get(s, {})
            if "hold" not in result:
                continue
            prior = readings(db, s, origin - 25 * 3600 + 1, origin)
            forecasted = b["eligible"][:, j].astype(float)
            folded = b["paired"][:, j].astype(float)
            old = forecast(prior, origin, forecasted, np.zeros(len(t)))
            if old is None:
                continue
            shifted = make(prior, origin, forecasted)
            np.testing.assert_allclose(shifted, old[:, 3], atol=1.0e-10, rtol=0)
            models = dict(
                base=a["base"][:, j].astype(float),
                hold=old[:, 0],
                eligible=forecasted,
                change=shifted,
                omit_pair=make(prior, origin, folded),
                one_day=make(prior, origin, forecasted, 24),
            )
            observations = readings(db, s, origin + 1, end)
            for period, (lo, hi) in WINDOWS.items():
                stamps = sorted(
                    stamp
                    for stamp in observations
                    if origin + 3600 * lo < stamp <= origin + 3600 * hi
                )
                if not stamps:
                    continue
                at = np.searchsorted(t, stamps)
                np.testing.assert_array_equal(t[at], stamps)
                y = np.array([observations[u][0] for u in stamps])
                scores = {n: metric(f[at] - y) for n, f in models.items()}
                if period == "all":
                    for n in ("hold", "base"):
                        assert scores[n] == result[n]
                rows[period][s] = scores
    return rows


def study(root, archive):
    assert digest(archive) == ARCHIVE
    control = json.loads(CONTROL.read_bytes())
    reader = sqlite3.connect(
        archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    )
    cases = {k: check(k, root, reader, control["issues"][k]) for k in KEYS}
    reader.close()
    tables = {}
    for window in WINDOWS:
        rows = {k: v[window] for k, v in cases.items()}
        entries = [r for issue in rows.values() for r in issue.values()]
        n = sum(r["base"]["n"] for r in entries)
        starts = {
            k: {m: mean(r[m]["rmse"] for r in v.values()) for m in MODES}
            for k, v in rows.items()
            if v
        }
        sites = {
            s: {
                m: mean(v[s][m]["rmse"] for v in rows.values() if s in v) for m in MODES
            }
            for s in SITES
        }
        tables[window] = dict(
            starts=starts,
            sites=sites,
            n=n,
            equal={m: mean(v[m] for v in starts.values()) for m in MODES},
            pooled={
                m: (sum(r[m]["n"] * r[m]["rmse"] ** 2 for r in entries) / n) ** 0.5
                for m in MODES
            },
        )
    t = tables["all"]
    assert t["n"] == control["common"]["all"]["n"]
    for ref in ("base", "hold"):
        np.testing.assert_allclose(
            t["equal"][ref],
            control["common"]["all"]["equal"][ref],
            rtol=0,
            atol=1.0e-10,
        )
    checks = {}
    for ref in ("eligible", "hold"):
        gains = {k: v[ref] - v["change"] for k, v in t["starts"].items()}
        wins = sum(v > 0 for v in gains.values())
        leave = {k: mean(x for p, x in gains.items() if k != p) for k in gains}
        sites = {s: v["change"] / v[ref] for s, v in t["sites"].items()}
        lead = {l: r["equal"]["change"] / r["equal"][ref] for l, r in tables.items()}
        checks[ref] = dict(
            wins=wins,
            omissions=leave,
            sites=sites,
            periods=lead,
            passed=wins >= 5
            and min(leave.values()) > 0
            and max(max(sites.values()), max(lead.values())) <= 1.05,
        )
    return dict(summary=tables, comparisons=checks, records=cases)


if __name__ == "__main__":
    print(json.dumps(study(*map(Path, sys.argv[1:])), allow_nan=False, indent=2))
