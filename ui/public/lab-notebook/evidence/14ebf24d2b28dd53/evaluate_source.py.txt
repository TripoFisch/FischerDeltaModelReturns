"""Independent point, uncertainty and threshold scores. No new models."""

import sys

import numpy as np

from collect_source import CHALLENGE, DEV, read, save
from dynamic_source import CONTROLS, forecast
from forcing_source import AREAS, DAY, NAMES, SEASONS, launch
from score_source import assess, safety, stats

PRIMARY = {"temp": "fortnight", "flow": "local_average"}
OTHER = {"temp": ("season_safe", "seven"), "flow": ("channel", "departure")}
WINDOWS = {"white": (9.0, 24.0), "green": (11.9, 21.9)}


def bounds(t, y, p):
    n = len(t)
    assert np.all(np.diff(t) == DAY)
    radii = np.full_like(p, np.nan)
    for d in range(14):
        for i in range(21 + d, n):
            stop = i - d - 1
            start = max(0, stop - 56)
            assert t[stop - 1] + (d + 1) * DAY < t[i]
            errors = p[start:stop, :, d] - y[start:stop, :, d, None]
            good = np.isfinite(errors).all(-1)
            count = good.sum()
            if count < 60:
                continue
            radius = (4 * (count + 1) + 4) // 5
            z = np.partition(abs(errors[good]), radius - 1, axis=0)[radius - 1]
            support = (good.sum(0) >= 20) & np.isfinite(p[i, :, d]).all(-1)
            radii[i, support, d] = z
    return radii


def limits(q, e):
    width = 2 * q.mean()
    return {
        "n": len(q),
        "coverage": np.mean(abs(e) <= q),
        "low": np.sum(e > q),
        "high": np.sum(e < -q),
        "width": width,
        "score": width + 10 * np.maximum(0.0, abs(e) - q).mean(),
        "rmse": np.mean(e**2) ** 0.5,
    }


def uncertainty(x, y, p, methods, ids):
    r = bounds(x["time"], y, p)
    out = {}
    i, j, d = np.indices(y.shape)
    for key, sel in (
        [("all", d >= 0), ("week2", d >= 7), ("day14", d == 13)]
        + [(f"block-{k}", i // 14 == k) for k in range(int(i.max()) // 14 + 1)]
        + [(NAMES[s], (j == a) & (d == 13)) for a, s in enumerate(ids)]
    ):
        ok = sel & np.isfinite(y) & np.isfinite(p[..., 0])
        paired = ok & np.isfinite(r[..., 0])
        summary = out[key] = {"available": ok.sum(), "paired": paired.sum()}
        if not paired.any():
            continue
        z = summary["methods"] = {}
        for k, name in enumerate(methods):
            z[name] = limits(r[..., k][paired], p[..., k][paired] - y[paired])
        primary = z[methods[-1]]
        summary["safe"] = bool(
            0.75 <= primary["coverage"] <= 0.85
            and all(primary[v] < z[m][v] for v in ("width", "score") for m in CONTROLS)
        )
    return out


def outside(v, lo, hi):
    return (v < lo) | (v > hi)


def alerts(y, p, methods, lo, hi):
    actual = outside(y, lo, hi)
    results = {
        "n": y.size,
        "hot": np.sum(y > hi),
        "cold": np.sum(y < lo),
        "events": actual.sum(),
    }
    z = results["methods"] = {}
    for m, v in zip(methods, p.T, strict=True):
        guessed = outside(v, lo, hi)
        z[m] = {
            "miss": np.sum(actual & ~guessed),
            "false": np.sum(~actual & guessed),
            "cold_miss": np.sum((y < lo) & (v >= lo)),
            "hot_miss": np.sum((y > hi) & (v <= hi)),
        }
    results["safe"] = bool(
        y.size > 0
        and all(
            z[methods[-1]][k] <= z[m][k] for k in ("miss", "false") for m in CONTROLS
        )
    )
    return results


def counts(y, p, methods, lo, hi):
    actual = outside(y, lo, hi).sum(1)
    if not len(y):
        return {"n": 0, "safe": False}
    results = {
        "n": len(actual),
        "days": actual.mean(),
        "weekly_event": (actual > 0).mean(),
    }
    z = results["methods"] = {}
    for m, v in zip(methods, p.transpose(2, 0, 1), strict=True):
        predicted = outside(v, lo, hi).sum(1)
        err = predicted - actual
        z[m] = {
            "mae": abs(err).mean(),
            "rmse": np.mean(err**2) ** 0.5,
            "brier": np.mean((predicted > 0) != (actual > 0)),
        }
    q = z[methods[-1]]
    results["safe"] = bool(
        all(q[k] < z[m][k] for k in ("rmse", "mae") for m in CONTROLS)
        and all(q["brier"] <= z[m]["brier"] for m in CONTROLS)
    )
    return results


def exposure(y, p, methods):
    out = {}
    for name, (a, b) in WINDOWS.items():
        for wk in range(2):
            true = y[:, :, wk * 7 : wk * 7 + 7]
            pred = p[:, :, wk * 7 : wk * 7 + 7]
            ok = np.isfinite(true) & np.isfinite(pred[..., 0])
            far = ok & (np.minimum(abs(true - a), abs(true - b)) > 0.5)
            full = ok.all(axis=-1)
            out[f"{name}-{wk + 1}"] = {
                "days": alerts(true[ok], pred[ok], methods, a, b),
                "far": alerts(true[far], pred[far], methods, a, b),
                "weeks": counts(true[full], pred[full], methods, a, b),
            }
    return out


def stability(y, p, n, methods, ids):
    e = p - y[..., None]
    dates = np.arange(len(e))
    rows = {}
    for k in range(14):
        z = e[dates % 14 == k]
        rows[str(k)] = {m: stats(z[..., j]) for j, m in enumerate(methods)}
    whole = {}
    complete = {}
    for j, m in enumerate(methods):
        a = e[..., j]
        whole[m] = {
            NAMES[g]: [stats(a[:, q, d]) for d in range(14)] for q, g in enumerate(ids)
        }
        complete[m] = assess(np.where(n == 24, a, np.nan), ids)
    support = {
        k: [
            row[methods[-1]]["rmse"] / row[k]["rmse"] - 1
            if row[k] and row[k]["rmse"] > 0
            else None
            for row in rows.values()
        ]
        for k in CONTROLS
    }
    candidate = complete[methods[-1]]
    return {
        "offsets": rows,
        "change": support,
        "improved": {
            k: sum(v is not None and v < 0 for v in seq) for k, seq in support.items()
        },
        "complete": complete,
        "passed": all(not safety(candidate, complete[k]) for k in CONTROLS),
        "leads": whole,
    }


def run(y):
    fit = read("source-fits.json")["main"]
    risk, biota, robust = {}, {}, {}
    for s in SEASONS:
        x, target, n = launch(y, s)
        models = forecast(x, fit, "main")
        for group, ids in AREAS.items():
            key = s + "-" + group
            kind = group.split("-")[-1]
            choices = CONTROLS + (PRIMARY[kind],)
            obs = target[:, ids]
            pred = np.stack([models[k][:, ids] for k in choices], axis=-1)
            risk[key] = uncertainty(x, obs, pred, choices, ids)
            if kind == "temp":
                biota[key] = exposure(obs, pred, choices)
            robust[key] = stability(obs, pred, n[:, ids], choices, ids)
    for name, z in (("range", risk), ("exposure", biota), ("stability", robust)):
        save(f"{name}-{y}.json", z)


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        run(DEV)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_source import verify

        verify()
        for year in CHALLENGE:
            run(year)
    else:
        raise ValueError("Specify development or challenge.")
