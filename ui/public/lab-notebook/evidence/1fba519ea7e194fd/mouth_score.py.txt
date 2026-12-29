"""Validate sealed forecasts and measure errors at every eligible start.

A reversal is the first sample on the other side of the quiet band. A gap
resets this test. Events have the same new direction and continuous observed
support between them. The ordered matching maximizes the number of pairs
within six samples. Report unmatched events alongside the paired timing error.
"""

import json
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

from meter_tides import PERIODS, parts
from mouth_seal import HERE, WORK, digest, series


def turns(x, valid, quiet):
    # To use exactly the same continuous segments, censor both series first.
    seg = (~valid).cumsum()
    idx = np.flatnonzero(valid & (abs(x) > quiet))
    change = (np.signbit(x[idx[1:]]) != np.signbit(x[idx[:-1]])) & (
        seg[idx[1:]] == seg[idx[:-1]]
    )
    return idx[1:][change], seg


def pair(a, b, q=6):
    # Earliest feasible, order-preserving, maximum-cardinality assignment.
    k = 0
    dt = []
    for x in a:
        while k < len(b) and b[k] < x - q:
            k += 1
        if k < len(b) and b[k] <= x + q:
            dt.append(x - b[k])
            k += 1
    return dt


def events(x, y, quiet):
    v = np.isfinite(y)

    def groups(z):
        ix, g = turns(z, v, quiet)
        d = defaultdict(list)
        for i in ix:
            d[(g[i], z[i] < 0)].append(i)
        return d, len(ix)

    a, n = groups(x)
    b, m = groups(y)
    dt = [i for k, ii in a.items() for i in pair(ii, b.get(k, ()))]
    known = v & (abs(y) > quiet)
    return dict(
        targets=known.sum(),
        wrong=(known & (np.signbit(x) != np.signbit(y))).sum(),
        missed_hours=0.25 * ((y < -quiet) & (x >= -quiet)).sum(),
        false_hours=0.25 * ((y > quiet) & (x < -quiet)).sum(),
        actual=m,
        matched=len(dt),
        missed=m - len(dt),
        false=n - len(dt),
        minutes=15 * sum(abs(i) for i in dt),
        lag=15 * sum(dt),
    )


def algebra():
    z = np.array([1.0, 1.0, -1.0, -1.0, 1.0, 1.0, -1.0])
    a = events(z, z, 0)
    assert (
        a["matched"] == 3 and a["missed"] == 0 and a["false"] == 0 and a["minutes"] == 0
    )
    assert events(z, np.where(np.arange(7) == 3, np.nan, z), 0)["actual"] == 2
    assert events(z, z, 1.0)["actual"] == 0
    assert pair([11, 15], [5, 12]) == [6, 3]
    v = np.repeat(z, 10)
    a = events(np.r_[v[:2], v[:-2]], v, 0.0)
    assert a["minutes"] == 90 and a["lag"] == 90 and a["matched"] == 3
    assert events(np.ones(7), z, 0.0)["missed"] == 3
    return a


def evaluate(year):
    ledger = json.loads((HERE / f"mouth-seal-{year}.json").read_text())
    rows = []
    timing = []
    coverage = []
    overlay = ["solver", "bump", "inverse", "partial", "swap"]
    for site, (data, checks) in series(year):
        assert checks["count"] == ledger["inputs"][site]["count"]
        for tag, c in ledger["cases"].items():
            if c["site"] != site:
                continue
            ident = dict(year=year, site=site, label=c["case"], delay=c["delay"])
            if "skip" in c:
                coverage.append(dict(**ident, reason=c["skip"]))
                continue
            with np.load(WORK / f"{year}-{tag}.npz") as z:
                p = dict(z.items())
                assert {k: digest(a) for k, a in p.items()} == c["checks"]
            t = c["start"] + np.arange(1, 4 * c["hours"] + 1) * 900
            h = (t - c["start"]) / 3600
            for mode, scale, delta in [
                ("nominal", 1.0, 0),
                ("clean", 1.0, 0),
                ("high", 1.03, 0),
                ("low", 0.97, 0),
                ("early", 1.0, -900),
                ("late", 1.0, 900),
            ]:
                obs, ok = map(
                    np.array,
                    zip(*[data.get(int(i + delta), [np.nan, False]) for i in t]),
                )
                obs = obs.astype(float) * scale
                if mode == "clean":
                    obs[~ok] = np.nan
                usable = np.isfinite(obs)
                if mode == "nominal":
                    coverage.append(
                        dict(
                            **ident,
                            samples=usable.sum(),
                            hours=c["hours"],
                            active=c["active"],
                            reason="accepted" if usable.mean() >= 0.8 else "targets",
                            residual=c.get("fractional_residual"),
                        )
                    )
                if usable.mean() < 0.8:
                    continue
                for band, (lo, hi) in PERIODS.items():
                    j = usable & (h > lo) & (h <= hi)
                    if j.sum() < 0.8 * 4 * (hi - lo):
                        continue

                    def rms(v):
                        return np.sqrt(np.mean(v**2))

                    errors = {k: rms(v[j] - obs[j]) for k, v in p.items()}
                    for name, v in p.items():
                        b = "solver" if name in overlay else "quarter"
                        e = v[j] - obs[j]
                        row = dict(
                            **ident,
                            source=b,
                            band=band,
                            mode=mode,
                            method=name,
                            n=j.sum(),
                            ref=errors[b],
                            value=errors[name],
                            hold=errors["steady"],
                            bias=e.mean(),
                            wrong=np.mean(np.signbit(v[j]) != np.signbit(obs[j])),
                        )
                        if mode == "nominal" and band == "whole":
                            part = parts(v, obs, j)
                            row.update(
                                slow=part["slow"],
                                swing=part["swing"],
                                interior=part["full"],
                            )
                            for level, quiet in [
                                ("native", 0.0),
                                ("buffer", 0.03 * c["tidal_scale"]),
                            ]:
                                a = events(v, obs, quiet)
                                timing.append(
                                    dict(**ident, method=name, rule=level, **a)
                                )
                        rows.append(row)
    for name, d in [("skill", rows), ("events", timing), ("support", coverage)]:
        pd.DataFrame(d).to_csv(
            HERE / f"mouth-{name}-{year}.csv", index=False, float_format="%.10g"
        )
    print(year, len(rows), flush=True)


if __name__ == "__main__":
    print(algebra())
    for year in map(int, sys.argv[1:]):
        evaluate(year)
