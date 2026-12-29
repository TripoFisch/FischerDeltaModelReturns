"""Point and change scores on the same cases, with explicit overlap."""

import numpy as np

from gridley_history import change

PERIODS = {
    "all": (0, 336),
    "day1": (0, 24),
    "days2to7": (24, 168),
    "week2": (168, 336),
    "day14": (312, 336),
    "within14d_of_bulletin": (0, 316),
    "beyond14d_of_bulletin": (316, 336),
}
OP = tuple(PERIODS)
MAIN = ("all", "day1", "week2", "day14")


def scalar(v):
    return float(v) if np.isfinite(v) else None


def point(error):
    ok = np.isfinite(error)
    if not ok.any():
        return {"n": 0}
    x = np.asarray(error)[ok]
    return {
        "n": len(x),
        "rmse": np.sqrt(np.mean(x * x)),
        "mae": np.mean(abs(x)),
        "bias": np.mean(x),
        "p90": np.quantile(abs(x), 0.9),
        "max": np.max(abs(x)),
    }


def event(y, f, base):
    # A changed level is relative to the same observed starting flow.
    actual = change(base, y)
    pred = change(base, f)
    ok = np.isfinite(y) & np.isfinite(f) & np.isfinite(base)
    return {
        "n": int(ok.sum()),
        "changed": int((ok & (actual != 0)).sum()),
        "caught": int((ok & (actual != 0) & (pred == actual)).sum()),
        "false": int((ok & (pred != 0) & (pred != actual)).sum()),
        "missed": int((ok & (actual != 0) & (pred != actual)).sum()),
    }


def matched(rows, names, periods=MAIN, strict=True):
    # Sources can have different lengths. Preserve missing verification.
    result = {}
    for key in periods:
        i, j = PERIODS[key]
        y = np.array([r["y"][i:j] for r in rows])
        z = np.array([r["base"] for r in rows])[:, None]
        pred = {name: np.array([r["f"][name][i:j] for r in rows]) for name in names}
        ok = np.isfinite(y)
        if strict:
            for v in pred.values():
                ok &= np.isfinite(v)
        scores = {}
        for name, v in pred.items():
            mask = ok & np.isfinite(v)
            actual = np.where(mask, y, np.nan)
            err = np.where(mask, v - y, np.nan)
            p = point(err)
            if p["n"]:
                p["events"] = event(actual, v, z)
                issues = [point(e) for e in err if np.isfinite(e).any()]
                p["issues"] = len(issues)
                p["equal_issue_rmse"] = np.sqrt(
                    np.mean([e["rmse"] ** 2 for e in issues])
                )
                p["equal_issue_mae"] = np.mean([e["mae"] for e in issues])
                p["signed_error_million_m3"] = np.nansum(err) * 0.0036
            scores[name] = p
        result[key] = scores
    return result


def mini(rows, names, periods=MAIN):
    z = matched(rows, names, periods)
    return {
        period: {
            key: {
                n: v
                for n, v in score.items()
                if n in ("n", "mae", "rmse", "p90", "bias")
            }
            for key, score in t.items()
        }
        for period, t in z.items()
    }


def by_case(rows, names):
    return {r["start"]: mini([r], names) for r in rows}


def influence(rows, names):
    if len(rows) < 2:
        return {}
    return {
        r["start"]: mini(
            [v for v in rows if v["start"] != r["start"]], names, ("all", "day14")
        )
        for r in rows
    }


def daily(rows, names):
    y = np.array([r["y"] for r in rows])
    f = {k: np.array([r["f"][k] for r in rows]) for k in names}
    mask = np.isfinite(y)
    for v in f.values():
        mask &= np.isfinite(v)
    return {
        k: [point(v[:, day, :]) for day in range(14)]
        for k, p in f.items()
        for v in [np.where(mask, p - y, np.nan).reshape(len(rows), 14, 24)]
    }
