"""Compare observed expansion with receding high-flow support."""

import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from belt import bounds, evaluate
from checksources import histories, priors, save, scenes
from scipy.stats import spearmanr


def age(daily, when, opening):
    delta = 0
    while when in daily:
        if daily[when] >= opening:
            return delta, True
        when -= timedelta(days=1)
        delta += 1
    return delta - 1, False


def comparison(photos, day, limit, kind):
    present = photos[day]
    if kind == "raw":
        return present["flag"], present["ok"], []
    if kind == "preceding":
        candidates = sorted(d for d in photos if d[:4] == day[:4] and d < day)
        if not candidates:
            return None, None, []
        keys = candidates[-1:]
    else:
        keys = sorted(
            d
            for d, r in photos.items()
            if d[:4] != day[:4] and r["daily"] and r["daily"]["q"] <= limit
        )
    assert keys and day not in keys
    bg = np.stack([photos[d]["flag"] for d in keys])
    ok = np.stack([photos[d]["ok"] for d in keys])
    permanent = 2 * (bg & ok).sum(axis=0) > ok.sum(axis=0)
    return present["flag"] & ~permanent, present["ok"] & ok.any(axis=0), keys


def assess(records, length, prior):
    summary = {}
    for driver in ("q", "q3", "q7"):
        rows = [
            r
            for r in records.values()
            if r["states"]["flag"][str(length)]["coverage"] >= 0.65
            and r["history"][driver] is not None
        ]
        area = [r["fraction"][str(length)] for r in rows]
        flow = [r["history"][driver] for r in rows]
        rho = (
            spearmanr(area, flow).statistic
            if len(rows) >= 3 and np.ptp(area) > 0
            else None
        )
        summary[driver] = {
            "rho": float(rho) if rho is not None else None,
            "n": len(rows),
        }
    for key in ("150", "300", "600", "through"):
        summary[key] = evaluate(records, prior, key, "flag", length)
    return summary


def run(source, target, boundary, out):
    photos, layers, (x, y) = scenes(source, target, boundary)
    daily = histories(source)
    limit = priors()
    output = {}
    for mode in ("raw", "background", "preceding"):
        records = {}
        for d, p in sorted(photos.items()):
            if p["daily"] is None:
                continue
            wet, ok, keys = comparison(photos, d, limit["single"], mode)
            if wet is None:
                continue
            interval = {
                k: age(daily, date.fromisoformat(d), limit[k])
                for k in ("single", "opening", "pair")
            }
            area = {}
            states = {}
            for length in (300, 600):
                r = abs((np.arange(wet.shape[0]) + 0.5 - y) * 30) <= length / 2
                assert ok[r].any()
                area[str(length)] = float((ok[r] & wet[r]).sum() / ok[r].sum())
                states[str(length)] = bounds(
                    {"ok": ok, "flag": wet}, layers, x, y, "flag", length
                )
            records[d] = {
                "history": p["daily"],
                "states": {"flag": states},
                "ages": interval,
                "reference": keys,
                "fraction": area,
            }
        metrics = {str(n): assess(records, n, limit) for n in (300, 600)}
        output[mode] = {"records": records, "scores": metrics}
        print(
            mode,
            [
                (
                    k,
                    r["q"],
                    r["q7"],
                    r["300"]["metrics"]["opening"],
                    r["through"]["metrics"]["opening"],
                )
                for k, r in metrics.items()
            ],
        )
        if mode == "background":
            print(
                "falling days",
                [
                    (d, r["ages"]["opening"], r["states"]["flag"]["300"]["width"])
                    for d, r in records.items()
                    if r["history"]["q"] < limit["opening"]
                ],
            )
    save(out / "expansion.json", output)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
