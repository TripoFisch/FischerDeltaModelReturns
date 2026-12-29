"""2023-only residual calibration. Purge overlapping target days in self-checks."""

import sys

import numpy as np

from assess_feather import SPLIT, years
from feather_data import SITES, launch
from feather_inputs import DAY, save
from merge_feather import merged

METHODS = ("pooled", "site", "lead", "state")


def heat_state(x):
    daily = x["days"][:, -7:, :4]
    spread = np.nanstd(daily, axis=1)
    spread[np.isfinite(daily).sum(1) < 4] = np.nan
    return spread


def uncertainty(y, case="main"):
    x0, z0 = launch(2023)
    q0, _ = merged(x0, "main")
    actual = z0["daily"]
    residual = actual - q0
    training = heat_state(x0)
    split = np.nanmedian(training, axis=0)
    x, z = launch(y, case)
    level = heat_state(x)
    q, _ = merged(x, case)
    target = z["daily"]
    methods = {m: np.full(q.shape + (6,), np.nan) for m in METHODS}
    for i, t in enumerate(x["start"]):
        allowed = abs(t - x0["start"]) >= 14 * DAY
        assert y == 2023 or allowed.all()
        for j in range(4):
            same = (
                allowed
                & (np.isfinite(training[:, j]))
                & ((training[:, j] > split[j]) == (level[i, j] > split[j]))
            )
            for lead in range(14):
                if not np.isfinite(q[i, lead, j]):
                    continue
                window = slice(max(0, lead - 2), min(14, lead + 3))
                data = {
                    "pooled": residual[allowed].ravel(),
                    "site": residual[allowed, :, j].ravel(),
                    "lead": residual[allowed, window, j].ravel(),
                    "state": residual[same, window, j].ravel(),
                }
                obs = actual[allowed, :, j]
                for key, v in data.items():
                    values = v[np.isfinite(v)]
                    if len(values) < 12 or (
                        key == "state" and not np.isfinite(level[i, j])
                    ):
                        continue
                    expected = q[i, lead, j] + values
                    a, b = np.quantile(expected, (0.1, 0.9))
                    rates = [float(np.mean(expected > c)) for c in (17.5, 20.5)]
                    climates = [
                        float(np.mean(obs[np.isfinite(obs)] > c)) for c in (17.5, 20.5)
                    ]
                    methods[key][i, lead, j] = [a, b, *rates, *climates]
    return q, target, methods


def table(y, q, z):
    a, b = z[..., 0], z[..., 1]
    ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(q) & np.isfinite(y)
    if not ok.any():
        return None
    target = y[ok]
    low, high = a[ok], b[ok]
    width = high - low
    score = width + 10 * np.maximum(0, low - target) + 10 * np.maximum(0, target - high)
    good = (low <= target) & (target <= high)
    out = {
        "n": len(target),
        "coverage": good.mean(),
        "below": int((target < low).sum()),
        "above": int((target > high).sum()),
        "width": width.mean(),
        "score": score.mean(),
    }
    for j, c in enumerate((17.5, 20.5)):
        event = (target > c).astype(float)
        raw = (q[ok] > c).astype(float)
        prob = z[..., 2 + j][ok]
        climate = z[..., 4 + j][ok]
        out[str(c)] = {
            "events": int(event.sum()),
            "forecast": np.mean((prob - event) ** 2),
            "raw": np.mean((raw - event) ** 2),
            "climate": np.mean((climate - event) ** 2),
            "miss": int(((prob < 0.5) & (event > 0)).sum()),
            "false": int(((prob >= 0.5) & (event == 0)).sum()),
        }
    return out


def report(q, y, bounds):
    out = {}
    valid = np.logical_and.reduce([np.isfinite(v[..., 0]) for v in bounds.values()])
    for k, v in bounds.items():
        rows = {}
        for name, ix in {"entire": np.arange(len(q)), **SPLIT}.items():
            agg = {}
            for site in ("all", *SITES):
                j = slice(None) if site == "all" else SITES.index(site)
                fields = {}
                for label, day in (
                    ("all", slice(None)),
                    ("week2", slice(7, None)),
                    ("day14", 13),
                ):
                    idx = (ix, day, j)
                    fields[label] = table(y[idx], q[idx], v[idx])
                agg[site] = fields
            rows[name] = agg
        common = np.where(valid, y, np.nan)
        rows["same_days"] = table(common, q, v)
        rows["same_last"] = table(common[:, 13], q[:, 13], v[:, 13])
        rows["leads"] = [table(y[:, h], q[:, h], v[:, h]) for h in range(14)]
        out[k] = rows
    return out


if __name__ == "__main__":
    for yr in years(sys.argv[1]):
        a, b, methods = uncertainty(yr)
        q = report(a, b, methods)
        save("bounds-" + str(yr), q)
        for name, d in q.items():
            print(
                yr,
                name,
                [
                    (key, v["n"], round(v["coverage"], 3), round(v["score"], 2))
                    for key, v in d["entire"]["all"].items()
                    if v
                ],
            )
