"""Diagnostic stress test on the separately studied 2023 high-flow images."""

import numpy as np
from archives import BASE, digest, emit, source
from forward import freeze, forward, MAIN, TARGETS, NAMES
from series import training
from banks216 import inputs


def controls():
    options = source("scenes.json")["scenes"]
    dates = {v["utc"][:10]: k[:4] for k, v in options.items() if v["eligible"]}
    rows = {
        k: dict(v, sensor=dates[k]) for k, v in inputs().items() if k.startswith("2023")
    }
    for v in rows.values():
        if v["spectral"][0].mean() < 0.65:
            del v["spectral"]
    return rows


def score_flood(cases):
    out = {}
    for period in ("broad", "low", "high", "moderate", "all"):
        rows = {
            d: r
            for d, r in cases.items()
            if period == "all"
            or (period == "low" and r["q"] < 50.0)
            or (period == "moderate" and 50 <= r["q"] <= 500.0)
            or (period == "high" and r["q"] > 100.0)
            or (period == "broad" and r["q"] > 500.0)
        }
        view = out[period] = {}
        for sensor in ("qa", "spectral", "agreement"):
            subset = {
                k: v["errors"][sensor] for k, v in rows.items() if sensor in v["errors"]
            }
            if not subset:
                continue
            scores = {
                arm: np.array([r[arm] for r in subset.values()], dtype=int)
                .sum(axis=0)
                .tolist()
                for arm in NAMES
            }
            delta = {}
            for arm in TARGETS:
                contrasts = delta[arm] = {}
                for base in (*MAIN, *TARGETS):
                    if arm == base:
                        continue
                    gains = [r[base][4] - r[arm][4] for r in subset.values()]
                    contrasts[base] = dict(
                        total=sum(gains),
                        without_best=sum(gains) - max(gains),
                        wins=sum(x > 0 for x in gains),
                        losses=sum(x < 0 for x in gains),
                    )
            view[sensor] = dict(n=len(subset), counts=scores, comparisons=delta)
    gates = {}
    for arm in TARGETS:
        gates[arm] = all(
            out[p].get(op, {}).get("n", 0) >= 2
            for p in ("moderate", "broad")
            for op in ("qa", "spectral", "agreement")
        )
        if gates[arm]:
            for op in ("qa", "spectral", "agreement"):
                for k in MAIN:
                    gates[arm] &= (
                        out["all"][op]["comparisons"][arm][k]["without_best"] > 0
                        and out["broad"][op]["comparisons"][arm][k]["total"] >= 0
                    )
    return dict(groups=out, passes=gates)


def run():
    freeze()
    old = training()
    rows = controls()
    both = {
        k: dict(r, qa=r["agreement"])
        for k, r in rows.items()
        if r["agreement"][0].mean() >= 0.65
    }
    report = dict(
        input=digest(BASE / "frozen.json"),
        columns=["valid", "wet", "false_wet", "false_dry", "wrong"],
        runs={},
    )
    for shift in (0.0, 0.12, -0.12):
        cases = forward(old, rows, shift)
        # The second score uses strictly agreeing labels. Only targets change.
        matched = forward(old, both, shift)
        for k, row in matched.items():
            cases[k]["errors"]["agreement"] = row["errors"]["qa"]
        scores = score_flood(cases)
        report["runs"][str(shift)] = dict(**scores, dates=cases)
    return report


if __name__ == "__main__":
    result = run()
    for delta, rows in result["runs"].items():
        print(delta, rows["passes"])
        for period, rec in rows["groups"].items():
            print(
                period,
                {
                    op: [v["n"], *[v["counts"][k][4] for k in (*MAIN, *TARGETS)]]
                    for op, v in rec.items()
                },
            )
    emit(result, "flood")
