"""Complete-day peaks on the observed hourly clock. Never impute a tide."""

import numpy as np
from support_strait import dump

from archive_shelf import SITES, ST
from shelf_scores import targets
from shelf_support import TRAIN_END

KEYS = (
    "control",
    "weighted",
    "slow",
    "published",
    "published_recent",
    "published_weighted",
)
SPANS = {"full": (0, 336), "short": (0, 48), "week1": (0, 168), "week2": (168, 336)}


def extremes(y, p, limit, sign):
    target = np.argmax(sign * y, axis=1)
    model = np.argmax(sign * p, axis=1)
    row = np.arange(len(y))
    difference = p[row, model] - y[row, target]
    lag = model - target
    observed = sign * y > sign * limit
    alert = sign * p > sign * limit
    errors = (p - y)[observed]
    return {
        "rmse_m": np.sqrt(np.mean(difference**2)),
        "mae_m": np.mean(abs(difference)),
        "bias_m": np.mean(difference),
        "mean_abs_h": np.mean(abs(lag)),
        "mean_h": np.mean(lag),
        "over_six": int((abs(lag) > 6).sum()),
        "hits": int((observed & alert).sum()),
        "miss": int((observed & ~alert).sum()),
        "false": int((~observed & alert).sum()),
        "conditional_rmse_m": np.sqrt(np.mean(errors**2)) if len(errors) else None,
    }


def measure(y, pred, limits):
    # Use the same complete-day mask for timing and conditional levels.
    yy = y.reshape(y.shape[0], -1, 24)
    valid = np.isfinite(yy).all(2)
    for p in pred.values():
        valid &= np.isfinite(p.reshape(yy.shape)).all(2)
    selected = yy[valid]
    cases = valid.sum(1)
    out = {
        "launches": int((cases > 0).sum()),
        "coverage": cases.tolist(),
        "days": len(selected),
    }
    if out["launches"] >= 4:
        for signal, k, threshold in ((1, "high", limits[1]), (-1, "low", limits[0])):
            out[k] = {
                name: extremes(selected, p.reshape(yy.shape)[valid], threshold, signal)
                for name, p in pred.items()
            }
    return out


def score(observed, pred, limits):
    result = {}
    for band, (start, stop) in SPANS.items():
        stations = {}
        for j, s in enumerate(SITES):
            row = measure(
                observed[:, start:stop, j],
                {k: v[:, start:stop, j] for k, v in pred.items()},
                limits[j],
            )
            stations[s] = row
        for label, group in (("bay", SITES[:7]), ("coast", SITES[7:])):
            eligible = [s for s in group if "high" in stations[s]]
            summary = {"stations": eligible}
            if eligible:
                for which in ("high", "low"):
                    means = {}
                    for k in pred:
                        series = [stations[s][which][k] for s in eligible]
                        means[k] = {
                            v: float(np.mean([a[v] for a in series]))
                            if all(a[v] is not None for a in series)
                            else None
                            for v in (
                                "rmse_m",
                                "mae_m",
                                "bias_m",
                                "mean_abs_h",
                                "conditional_rmse_m",
                            )
                        }
                        means[k].update(
                            {
                                v: sum(a[v] for a in series)
                                for v in ("hits", "miss", "false", "over_six")
                            }
                        )
                    summary[which] = means
            stations[label] = summary
        result[band] = stations
    return result


def main():
    src = dict(np.load(ST / "inputs.npz"))
    fit = src["obs"][src["t"] < TRAIN_END]
    levels = np.nanquantile(fit, [0.05, 0.95], axis=0).T
    limit = {
        s: row.tolist() if np.isfinite(row).all() else None
        for s, row in zip(SITES, levels)
    }
    observed = targets(src)
    scores = {"limits": limit}
    for delay in (1, 5):
        with np.load(ST / f"forecast-{delay}.npz") as archive:
            pred = {k: archive[k] for k in KEYS}
        scores[str(delay)] = score(observed, pred, levels)
    dump("high-water", scores)


def test_daily_support():
    x = np.tile(np.arange(24.0), (5, 2))
    y = x.copy()
    y[0, 1] = np.nan
    report = measure(x, {"lag": y}, [2, 20])
    assert report["days"] == 9 and report["launches"] == 5
    assert report["high"]["lag"]["mean_abs_h"] == 0
    t = extremes(x, np.roll(x, -1, axis=1), 20, 1)
    assert t["rmse_m"] == 0 and t["mean_abs_h"] == 1


if __name__ == "__main__":
    main()
