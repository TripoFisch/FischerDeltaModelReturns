"""Forecast-reference and solar interaction alternatives.

The two development results are known. Freeze all choices before 2017.
"""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

import trial
from fetch_gates import A8, SL, lock, put, sha
from retry import canonical
from trial import (
    BASE,
    COMBINED,
    DAY,
    OUT,
    QUARTER,
    STRESS,
    TEMPERATURE,
    air,
    error,
    evaluation,
    features,
    fit,
    harmonic,
    pooled,
    r,
    response,
    window,
)


def trailing(x, width, initial):
    return np.convolve(
        np.r_[np.full(width - 1, initial), x], np.ones(width) / width, mode="valid"
    )


def atmospheric(train, history, query, raw, mixed):
    initial = raw[:DAY].mean()
    short = trailing(raw, DAY, initial)
    lead = QUARTER[:-1] + 0.125
    diff = short - initial
    starting = mixed[BASE] - mixed["mixed"]
    # Recover the fitted residual at zero without assuming the issue itself
    # has a valid thermometer reading.
    m = starting[0] * np.exp(max(0.0, query[0]) / 48.0)

    def interp(y):
        return np.interp(query, QUARTER, y)

    out = {}
    for tau in (24, 72):
        for name, q in (
            ("fortnight", short - raw.mean()),
            ("running", short - trailing(raw, 4 * DAY, initial)),
        ):
            out[name + str(tau)] = mixed[BASE] + 0.25 * interp(response(q, tau))
        target = (m + 0.25 * diff) * np.exp(-lead / 72.0)
        # dX/dt=(target - X)/tau, X(0)=m.
        out["offset" + str(tau)] = mixed["mixed"] + interp(
            m + response(target - m, tau)
        )
    return out, diff


def coupled(train, history, query, raw, mixed):
    x = features(history, COMBINED)
    beta = fit(train, x)
    ok = np.isfinite(train)
    a, b = beta[3], beta[7]
    length = max(1.0e-12, np.hypot(a, b))

    def columns(f, g, h):
        return f[:, [1, 5]] * ((g * f[:, 3] + h * f[:, 7]) / length)[:, None]

    xp = features(query, COMBINED)
    out = {}
    for name, g, h in (("phase", a, b), ("cross", -b, a)):
        q = columns(x, g, h)
        forecast = columns(xp, g, h) - q[ok].mean(0)
        q = q[ok] - q[ok].mean(0)
        residual = (train - x @ beta)[ok]
        for ridge in (0.05, 0.5):
            fitted = np.linalg.solve(
                q.T @ q + ridge * ok.sum() * np.eye(2), q.T @ residual
            )
            out[f"{name}_{ridge:g}"] = mixed[BASE] + forecast @ fitted
    daily = np.ptp(raw.reshape(14, DAY), axis=1)
    assert np.median(daily) > 1.0e-8
    ratio = np.clip(daily / np.median(daily), 0.5, 1.5) - 1.0
    sun = xp[:, [1, 5]] @ beta[[1, 5]]
    scale = ratio[np.clip(np.floor(query / 24.0).astype(int), 0, 13)]
    for gain in (0.5, 1.0):
        out[f"range_{gain:g}"] = mixed[BASE] + gain * sun * scale
    return out


def candidates(train, history, query, raw):
    mixed = harmonic(train, history, query)
    changes, diff = atmospheric(train, history, query, raw, mixed)
    extra = coupled(train, history, query, raw, mixed)
    baseline = {m: mixed[m] for m in ("last", "day", BASE)}
    return {**baseline, **changes, **extra}, np.interp(query, QUARTER, np.r_[0.0, diff])


def calculate(year, source, previous):
    details = {}
    with patch.object(trial, "unpack", canonical):
        dataset = trial.load_year(year)
    for site in (SL, A8):
        key = site + "-" + TEMPERATURE
        for launch in (1, 2):
            issue = f"{year}07{1 + 14 * launch}00"
            name = key + "_" + issue
            details[name] = {}
            traces = {}
            for stress in STRESS:
                v = window(dataset[key], launch, stress)
                original = previous["fields"][name][stress]
                assert v.support == original["support"]
                if "metrics" not in original:
                    continue
                driver = air(source[issue], site, stress)
                p, sign = candidates(v.train, v.history, v.query, driver)
                record = details[name][stress] = {
                    "support": v.support,
                    "metrics": {},
                    "observed_deg_h": original["observed_deg_h"],
                }
                for m, vals in p.items():
                    traces[stress + "_" + m] = vals
                    if stress == "primary":
                        row = evaluation(v.obs, vals, sign, True)
                    else:
                        row = {
                            "rmse": error(v.obs, vals),
                            "late": error(v.obs[7 * DAY :], vals[7 * DAY :]),
                        }
                    if m in original["metrics"]:
                        assert row == original["metrics"][m]
                    record["metrics"][m] = row
            if traces:
                with (OUT / ("alternate_" + name + ".npz")).open("xb") as target:
                    np.savez_compressed(target, **traces)
    return details


def choose(fields):
    issues = [s["primary"] for s in fields.values() if "primary" in s]
    assert len(issues) == 2
    scores = pooled(issues, issues[0]["metrics"])

    def gate(prefixes):
        ranking = sorted(
            [m for m in scores if m.startswith(prefixes)], key=scores.__getitem__
        )
        eligible = [
            m
            for m in ranking
            if all(s["metrics"][m]["rmse"] < s["metrics"][BASE]["rmse"] for s in issues)
        ]
        return {
            "eligible": eligible,
            "selected": eligible[0] if eligible else None,
            "contrast": eligible[0] if eligible else ranking[0],
        }

    return {
        "pooled": scores,
        "reference": gate(("fortnight", "running", "offset")),
        "tidal": gate(("phase", "cross")),
        "range": gate("range_"),
    }


def summary(fields, choices):
    report = {}
    for stress in STRESS:
        issues = {name: v[stress] for name, v in fields.items() if stress in v}
        summary = report[stress] = {"issues": list(issues), "full": len(issues) == 4}
        if not summary["full"]:
            continue
        scores = pooled(list(issues.values()), choices["pooled"])
        sites = {
            site: pooled(
                [x for k, x in issues.items() if k.startswith(site + "-")], scores
            )
            for site in (SL, A8)
        }
        summary.update(pooled=scores, site=sites)
        if stress == "primary":

            def exposure(m, records=issues):
                return r(
                    sum(
                        abs(s["metrics"][m]["degree_hours"] - s["observed_deg_h"])
                        for s in records.values()
                    )
                )

            summary["sum_abs_deg_h_error"] = {m: exposure(m) for m in scores}
        for k in ("reference", "tidal", "range"):
            test = choices[k]["contrast"]
            pct = r(100 * (scores[BASE] - scores[test]) / scores[BASE])
            both = all(vals[test] < vals[BASE] for vals in sites.values())
            worst = max(
                s["metrics"][test]["rmse"] - s["metrics"][BASE]["rmse"]
                for s in issues.values()
            )
            summary[k] = {
                "test": test,
                "gain_percent": pct,
                "both": both,
                "worst_issue_increase": r(worst),
                "passes_rmse": pct >= 5 and both and r(worst) <= 0.1,
            }
    return report


def main(mode):
    assert mode in ("alternate", "reserved")
    identity = lock(mode + ".sha256")
    source = json.loads(Path("forcing.json").read_bytes())
    assert source["identity"] == lock("forcing.sha256")
    year = 2016 if mode == "alternate" else 2017
    initial = "development" if year == 2016 else "transfer"
    earlier = json.loads(Path(initial + ".json").read_bytes())
    assert earlier["year"] == year and earlier["identity"] == lock(initial + ".sha256")
    if year == 2017:
        frozen = json.loads(Path("alternate.json").read_bytes())
        assert frozen["identity"] == lock("alternate.sha256")
    fields = calculate(year, source["cases"], earlier)
    report = {"identity": identity, "year": year, "fields": fields}
    if year == 2016:
        report["choices"] = choose(fields)
        print(report["choices"])
    else:
        report["origin"] = sha(Path("alternate.json").read_bytes())
        report["comparison"] = summary(fields, frozen["choices"])
        for k in ("reference", "tidal", "range"):
            print(k, report["comparison"]["primary"].get(k))
    report["private"] = {
        p.name: sha(p.read_bytes())
        for p in sorted(OUT.glob(f"alternate_*_{year}*.npz"))
    }
    put(Path(mode + ".json"), report)


if __name__ == "__main__":
    main(sys.argv[1])
