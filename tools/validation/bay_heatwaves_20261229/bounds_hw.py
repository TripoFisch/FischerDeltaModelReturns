"""Epoch-safe checks on the day-14 thermal error bar and shorter leads."""

import numpy as np

from archive_hw import CONTROL, DAY, THRESHOLDS, read, save, scenarios
from dose_hw import CHECK, TRIALS, daily

GROUPS = ("interior", "rivers")
POINTS = CONTROL + TRIALS
ALTS = ("discord", "recent", "recent3")
ALL = POINTS + ALTS


def signals(x, y, p):
    m = len(y)
    air = x["met"][:, 1:]
    # Three cycles, aligning valid dates before computing spread.
    stacked = np.stack([air[2:, :12], air[1:-1, 1:13], air[:-2, 2:]], axis=-1)
    delta = np.full((m, 14), np.nan)
    for d in range(14):
        delta[2:, d] = np.sqrt(np.mean(stacked[:, : d + 1].var(axis=-1), axis=1))
    out = [delta]
    for lead in (1, 3):
        squared = (y[:, :, lead - 1] - p[:, :, lead - 1]) ** 2
        err = np.full(m, np.nan)
        for i in range(lead + 4, m):
            # Windows exclude any forecasts whose targets end at issue.
            stop = i - lead
            recent = squared[max(0, stop - 7) : stop]
            if np.sum(np.isfinite(recent).any(axis=1)) >= 4:
                err[i] = np.nanmean(recent) ** 0.5
        out.append(np.broadcast_to(err[:, None], delta.shape))
    return np.stack(out, axis=-1)


def multiplier(history, today):
    n = np.sum(np.isfinite(history), axis=0)
    mean = np.nansum(history**2, axis=0) / np.maximum(n, 1)
    mask = (n >= 20) & np.isfinite(today) & (mean > 0)
    return np.sqrt(
        0.5 + 0.5 * np.divide(today**2, mean, out=np.ones_like(today), where=mask)
    )


def ranges(t, y, p, predictors):
    # Use the same group, daily mean support and lead for every method.
    assert np.all(np.diff(t) == DAY)
    residual = y[..., None] - p
    i_mid = POINTS.index("middle")
    index = np.r_[np.arange(len(POINTS)), np.repeat(i_mid, len(ALTS))]
    blocks = []
    for d in range(14):
        for i in range(d + 21, len(t)):
            stop = i - d - 1
            window = slice(max(0, stop - 56), stop)
            assert t[stop - 1] + (d + 1) * DAY < t[i]
            r = residual[window, :, d]
            ok = np.isfinite(r).all(axis=2)
            n = ok.sum()
            if n < 60:
                continue
            use = (
                (ok.sum(0) >= 20)
                & np.isfinite(y[i, :, d])
                & np.isfinite(p[i, :, d]).all(1)
            )
            if not use.any():
                continue
            factor = multiplier(predictors[window, d], predictors[i, d])
            diff = r[ok][:, index]
            diff[:, len(POINTS) :] *= factor
            rank = (4 * (n + 1) + 4) // 5
            w = np.partition(abs(diff), rank - 1, axis=0)[rank - 1]
            means = p[i, use, d][:, index]
            target = y[i, use, d]
            probs = []
            for a, b in THRESHOLDS.values():
                pool = means[:, None, :] + np.concatenate((diff, -diff))
                proba = np.mean((a <= pool) & (pool <= b), axis=1)
                truth = (target >= a) & (target <= b)
                probs.append((proba - truth[:, None]) ** 2)
            rows = np.where(use)[0]
            for j, gauge in enumerate(rows):
                blocks.append(
                    (i, d, gauge, means[j] - target[j], w, *[v[j] for v in probs])
                )
    if not blocks:
        return None
    return tuple(np.asarray(v) for v in zip(*blocks, strict=True))


def aggregate(error, width, white, green):
    n = len(error)
    low = (error > width).sum()
    high = (error < -width).sum()
    return {
        "n": n,
        "rmse": np.mean(error**2) ** 0.5,
        "bias": np.mean(error),
        "mae": np.mean(abs(error)),
        "coverage": (n - low - high) / n,
        "low": low,
        "high": high,
        "width": 2 * np.mean(width),
        "score": np.mean(2 * width + 10 * np.maximum(0.0, abs(error) - width)),
        "white": white.mean(),
        "green": green.mean(),
    }


def report(rows, gauges):
    if rows is None:
        return {}
    i, d, g, *values = rows
    out = {}
    for k, mask in (
        [("all", d >= 0), ("week2", d >= 7), ("day14", d == 13)]
        + [(f"block-{b}", i // 14 == b) for b in range(11)]
        + [(str(s) + "-day14", (g == j) & (d == 13)) for j, s in enumerate(gauges)]
    ):
        if not mask.any():
            continue
        data = out[k] = {
            m: aggregate(*[v[mask, j] for v in values]) for j, m in enumerate(ALL)
        }
        for m in ALL:
            q = data[m]
            q["pass"] = bool(
                0.75 <= q["coverage"] <= 0.85
                and all(
                    q[key] < data[r][key] for r in CHECK for key in ("width", "score")
                )
            )
    return out


def reduce_panels(out):
    episodes = [
        (k + "-" + b, v)
        for k, row in out.items()
        for b, v in row.items()
        if b.startswith("block-") and v["hold"]["n"] >= 100
    ]
    vals = {}
    for m in ALL:
        summary = vals[m] = {}
        summary["blocks"] = len(episodes)
        summary["weakest"] = min((v[m]["coverage"], k) for k, v in episodes)
        summary["exposed"] = sum(v[m]["coverage"] < 0.7 for k, v in episodes)
        for h in ("all", "week2", "day14"):
            data = [row[h] for row in out.values()]
            z = [r[m] for r in data]
            n = sum(r["n"] for r in z)
            low = sum(r["low"] for r in z)
            high = sum(r["high"] for r in z)
            panel = summary[h] = {
                "n": n,
                "coverage": (n - low - high) / n,
                "low": low,
                "high": high,
                "passed": sum(r["pass"] for r in z),
                "prob_better": {
                    k: sum(r[m][k] < r["smooth"][k] for r in data) for k in THRESHOLDS
                },
            }
            for field in ("width", "score", "bias", "mae", "rmse", "white", "green"):
                power = 2 if field == "rmse" else 1
                panel[field] = (sum(r[field] ** power * r["n"] for r in z) / n) ** (
                    1 / power
                )
    return vals


def run():
    results = {"spring": {}, "summer": {}}
    old = read("full-thermal.json")
    for year, season, x in scenarios():
        y, q = daily(year, season, x)
        for group in GROUPS:
            k = x[group]
            f = np.stack([q[m][:, k] for m in POINTS], axis=-1)
            warnings = signals(x, y[:, k], q["middle"][:, k])
            r = ranges(x["clock"], y[:, k], f, warnings)
            report_group = report(r, x["names"][k])
            key = f"{year}-{group}"
            results[season][key] = report_group
            if season == "summer":
                check = old[str(year)]["groups"][group]["ranges"]
                for model, h in check.items():
                    for window, scores in h.items():
                        for name, v in scores.items():
                            assert abs(v - report_group[window][model][name]) < 1e-9
            else:
                assert "day14" not in report_group and "week2" not in report_group
    summary = reduce_panels(results["summer"])
    save("bounds-full.json", results)
    save("bounds.json", summary)
    for name, v in summary.items():
        d = v["day14"]
        print(
            name,
            round(float(d["rmse"]), 4),
            round(float(d["coverage"]), 4),
            v["weakest"][1],
            round(float(v["weakest"][0]), 4),
            int(v["exposed"]),
            [int(v[h]["passed"]) for h in ("all", "week2", "day14")],
        )


if __name__ == "__main__":
    run()
