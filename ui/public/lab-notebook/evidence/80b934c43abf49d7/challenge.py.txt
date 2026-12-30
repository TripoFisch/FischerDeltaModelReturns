"""Response to archived issue age, calibration, transfer and dated support."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from arrival_cases import (
    BEYOND,
    PREFIX,
    PRIMARY,
    SLICES,
    SUPPLEMENT,
    Missing,
    group,
    prepare,
    summarize,
    verify,
)
from duration import regime
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window

REF = (
    Path(__file__).resolve().parents[1] / "budget216_duration_20261230" / "results.json"
)
SCENARIOS = {
    "nominal": 1,
    **{f"age_{age}": age for age in (0, 3, 6, 12, 24)},
    **{
        k: 1
        for k in (
            "slow_input",
            "slow_outlet",
            "hole_input",
            "hole_outlet",
            "high_input",
            "low_input",
        )
    },
}
HORIZONS = ("first", "full")


def shift(z, last):
    out = z.copy()
    out[0] = np.nan
    out[1 : last + 1] = z[:last]
    return out


def perturb(q, r, age, name):
    last = PREFIX - age
    out = {s: q[s].copy() for s in (r["target"], *r["dist_m"])}
    for s, z in out.items():
        is_input = s in r["dist_m"]
        side = "input" if is_input else "outlet"
        if name == "slow_" + side:
            out[s] = shift(z, last)
        if name == "hole_" + side:
            z[last - 1 : last + 1] = np.nan
        if name in ("high_input", "low_input"):
            z *= 1.05 if (name == "high_input") == is_input else 0.95
    return out


def instability(y, h, p):
    good = np.isfinite(y)
    y, h, p = y[good], h[good], p[good]
    gain = (h - y) ** 2 - (p - y) ** 2
    return [
        len(y),
        gain.sum(),
        2 * np.sum(np.abs((p - h) * y)),
        2 * np.sum((p - h) * y),
    ]


def bound(total):
    n, g, v, c = total

    def term(scale):
        return {
            "threshold": float(abs(g) / scale) if scale else None,
            "wins_at_5": bool(g > 0.05 * scale),
            "loses_at_5": bool(g < -0.05 * scale),
        }

    return {
        "n": int(n),
        "gain_sum_squares": g,
        "independent": term(v),
        "coherent": term(abs(c)),
    }


def cases(path):
    meta = receipt()
    routes = {k: r for k, r in meta["network"]["routes"].items() if meta["eligible"][k]}
    store = {}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            store[day] = frame(load_window(db, day, receipt=meta), t)
    return routes, store


def compact(rows, expected=7):
    stats = {k: summarize(list(v.values())) for k, v in rows.items()}
    valid = sum(v["starts"] for v in stats.values())
    supported = valid == len(rows) * expected
    categories = {
        "primary": PRIMARY,
        "transfer": [k for k in stats if k not in PRIMARY + SUPPLEMENT],
        "separate": SUPPLEMENT,
    }
    periods = {}
    passed = supported
    for g, sites in categories.items():
        z = group(stats, sites)
        details = {}
        for span in HORIZONS:
            site = {}
            for k in sites:
                if span not in stats[k].get("slices", {}):
                    continue
                a = stats[k]["slices"][span]
                h, p = a["hold"], a["plateau"]
                if h["rmse"] <= 0:
                    continue
                site[k] = {
                    "hold": h["rmse"],
                    "candidate": p["rmse"],
                    "n": p["n"],
                    "wins": p["wins"],
                    "starts": p["starts"],
                    "gain": 100 * (1 - p["rmse"] / h["rmse"]),
                }
            gain = z[span]["gain_pct"]["plateau"]
            ahead = sum(v["gain"] > 0 for v in site.values())
            material = sum(v["gain"] > 1 for v in site.values())
            worst = min([v["gain"] for v in site.values()], default=None)
            details[span] = {
                "gain": gain,
                "ahead": ahead,
                "over_one_pct": material,
                "worst": worst,
                "sites": site,
            }
            passed = (
                passed
                and len(site) == len(sites)
                and all(v["starts"] == expected for v in site.values())
            )
            if g == "primary":
                passed = (
                    passed
                    and gain >= 1
                    and ahead >= 3
                    and (span != "full" or worst >= -5)
                )
            if g == "transfer":
                passed = passed and gain >= 0
        periods[g] = details
    return {
        "pass": bool(passed),
        "cases": valid,
        "groups": periods,
        "missing": [
            [k, d, v["missing"]]
            for k, m in rows.items()
            for d, v in m.items()
            if "missing" in v
        ],
    }


def match(z, reference):
    if z["hold"]["daily_n"] != reference["daily_n"]:
        raise ArithmeticError("Support changed")
    for k, v in z.items():
        x = np.array(v["daily_rmse"], dtype=float)
        y = np.array(reference["methods"][k]["daily"], dtype=float)
        if not np.allclose(x, y, rtol=1.0e-9, atol=1.0e-11, equal_nan=True):
            raise ArithmeticError("Nominal score changed")


def evaluate(path):
    routes, station = cases(path)
    expected = json.loads(REF.read_bytes())["rows"]
    sensitivity = {k: {span: np.zeros(4) for span in HORIZONS} for k in routes}
    panel = {}
    deleted = {}
    for scenario, age in SCENARIOS.items():
        rows = {k: {} for k in routes}
        worst = 0.0
        for day, base in station.items():
            for k, r in routes.items():
                w = perturb(base, r, age, scenario)
                try:
                    pred = regime(prepare(k, r, w, age))
                    limited = {m: pred[m] for m in ("hold", "plateau")}
                    obs = w[r["target"]]
                    score = verify(obs, limited)
                    if scenario == "nominal":
                        match(score, expected[k][day])
                        for span in HORIZONS:
                            a, b = SLICES[span]
                            sensitivity[k][span] += instability(
                                obs[BEYOND + a : BEYOND + b],
                                limited["hold"].forecast[a:b],
                                limited["plateau"].forecast[a:b],
                            )
                    worst = max(worst, *(v.balance["error"] for v in limited.values()))
                    rows[k][day] = score
                except Missing as exc:
                    rows[k][day] = {"missing": str(exc)}
        panel[scenario] = {**compact(rows), "age": age, "closure": worst}
        if scenario == "nominal":
            for omitted in station:
                deleted[omitted] = compact(
                    {
                        k: {d: v for d, v in by.items() if d != omitted}
                        for k, by in rows.items()
                    },
                    6,
                )
    material = all(
        v["over_one_pct"] >= 3 for v in panel["nominal"]["groups"]["primary"].values()
    )
    stable = material and all(
        v["pass"] for part in (panel, deleted) for v in part.values()
    )
    return {
        "stress": panel,
        "omitted": deleted,
        "robust": stable,
        "target": {
            k: {span: bound(v) for span, v in d.items()} for k, d in sensitivity.items()
        },
    }


if __name__ == "__main__":
    out = evaluate(sys.argv[1])
    save(out, sys.argv[2])
    for label in ("stress", "omitted"):
        for name, v in out[label].items():
            g = v["groups"]
            print(
                name,
                v["pass"],
                v["cases"],
                *[
                    (round(float(g[k][s]["gain"]), 2), g[k][s]["over_one_pct"])
                    for k in ("primary", "transfer")
                    for s in HORIZONS
                ],
            )
    for k, d in out["target"].items():
        print(
            k,
            *[
                (
                    round(float(p["gain_sum_squares"]), 4),
                    *[
                        round(float(p[q]["threshold"]), 3)
                        if p[q]["threshold"] is not None
                        else None
                        for q in ("independent", "coherent")
                    ],
                )
                for p in d.values()
            ],
        )
