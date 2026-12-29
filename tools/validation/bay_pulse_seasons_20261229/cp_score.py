"""Paired comparison with equal-station error and contiguous launch resampling."""

import numpy as np
from forcing_source import NAMES, stamp

from cp_model import GROUPS


def stats(error, full=False):
    valid = np.isfinite(error)
    n = valid.sum((0, 2))
    s = np.nansum(error**2, (0, 2))
    a = np.nansum(np.abs(error), (0, 2))
    e = np.nansum(error, (0, 2))
    ok = n > 0
    if not ok.any():
        return {"n": 0}
    out = {
        "n": n.sum(),
        "stations": ok.sum(),
        "rmse": np.sqrt(np.mean(s[ok] / n[ok])),
        "mae": np.mean(a[ok] / n[ok]),
        "bias": np.mean(e[ok] / n[ok]),
        "p90": np.quantile(np.abs(error[valid]), 0.9),
    }
    if full:
        assert ok.all()
        out.update(site_rmse=np.sqrt(s / n), site_counts=n, site_bias=e / n)
    return out


def compare(pred, truth, count, dates, frame):
    seen = np.isfinite(truth) & np.isfinite(np.stack(list(pred.values()))).all(0)
    outcomes = {}
    for name, k in GROUPS.items():
        ok = seen[:, k]
        coverage = {
            "support": ok.sum(),
            "n": ok.size,
            "dates": np.unique(np.broadcast_to(dates[:, None], ok.shape)[ok]).size,
            "partial": (ok & (count[:, k] < 24)).sum(),
            "day14": ok[:, :, -1].sum(),
            "sites": NAMES[k],
        }
        rows = {}
        for label, v in pred.items():
            d = np.where(ok, v[:, k] - truth[:, k], np.nan)
            scores = {
                "all": stats(d, True),
                "last": stats(d[..., 13:], frame),
                "second": stats(d[..., 7:], frame),
            }
            if frame:
                scores.update(
                    first=stats(d[..., :1]),
                    seventh=stats(d[..., 6:7]),
                    complete=stats(np.where(count[:, k] == 24, d, np.nan)),
                )
            rows[label] = scores
        baseline = rows["base"]
        gates = {}
        for label, row in rows.items():
            ratios = row["all"]["site_rmse"] / baseline["all"]["site_rmse"]
            wins = (ratios < 1 - 1e-10).sum()
            better = all(
                row[p]["rmse"] < baseline[p]["rmse"] for p in ("all", "last", "second")
            )
            passes = (
                better
                and row["all"]["mae"] < baseline["all"]["mae"]
                and wins * 2 > len(ratios)
                and ratios.max() <= 1.05
            )
            gates[label] = {
                "pass": bool(passes),
                "wins": wins,
                "max_rel": ratios.max() - 1,
            }
        outcomes[name] = {"support": coverage, "results": rows, "gates": gates}
    return outcomes


def equal_dates(error, dates):
    v = []
    for a in np.moveaxis(error, 1, 0):
        active = np.isfinite(a)
        _, i = np.unique(dates[active], return_inverse=True)
        v.append(np.mean(np.bincount(i, weights=a[active] ** 2) / np.bincount(i)))
    return np.sqrt(np.mean(v))


def moving(errors):
    # Reuse the same launch indices for all gauges, models and lead times.
    length = 14
    n = next(iter(errors.values())).shape[0]
    start = np.random.default_rng(797).integers(0, n - length + 1, (2000, 8))
    idx = (start[..., None] + np.arange(length)).reshape(len(start), -1)[:, :n]
    replicates = {}
    good = np.ones(len(start), bool)
    for name, e in errors.items():
        numerator = np.nansum(e**2, axis=2)[idx].sum(1)
        count = np.isfinite(e).sum(2)[idx].sum(1)
        good &= (count > 0).all(1)
        replicates[name] = np.sqrt((numerator / np.maximum(count, 1)).mean(1))
    return {
        "blocks": len(start),
        "valid": good.sum(),
        "change": {
            k: np.quantile((v - replicates["base"])[good], [0.025, 0.5, 0.975])
            for k, v in replicates.items()
        },
    }


def stability(year, starts, dates, truth, pred):
    results = {}
    for region, k in GROUPS.items():
        p = {
            m: pred[m][:, k] - truth[:, k]
            for m in ("base", "pulse", "autumn", "front", "source")
        }
        score = {
            "all": moving(p),
            "last": moving({k: v[..., 13:] for k, v in p.items()}),
        }
        masks = {
            f"{month:02d}": (starts >= stamp(f"{year}-{month:02d}-01"))
            & (starts < stamp(f"{year}-{month + 1:02d}-01"))
            for month in (8, 9, 10, 11)
        }
        score["diagnostics"] = {}
        for name, e in p.items():
            rating = {
                "equal_dates": equal_dates(e, dates),
                "drop_station": [
                    stats(np.delete(e, j, axis=1))["rmse"] for j in range(e.shape[1])
                ],
                "months": {m: stats(e[ix]) for m, ix in masks.items()},
                "drop_month": {m: stats(e[~ix])["rmse"] for m, ix in masks.items()},
            }
            score["diagnostics"][name] = rating
        results[region] = score
    return results


def compact(summary):
    # The full study keeps candidate comparisons for the main clock.
    return {
        k: {
            "support": v["support"],
            "gates": v["gates"],
            "scores": {
                n: {q: a["rmse"] for q, a in r.items()} for n, r in v["results"].items()
            },
        }
        for k, v in summary.items()
    }
