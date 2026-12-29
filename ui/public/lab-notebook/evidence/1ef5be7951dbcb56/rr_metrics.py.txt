"""Pair clocks and support. Overlapping starts are not independent events."""

import numpy as np

from rr_source import FEATHER, read

THRESHOLD = 17.5
LEADS = {"all": slice(None), "week2": slice(7, 14), "day14": slice(13, 14)}


def groups(n):
    first = np.arange(0, 56, 14)
    spaced = np.arange(0, n, 14)
    return {
        "full": np.arange(n),
        "prior": first,
        "late": np.arange(56, n),
        "spaced": spaced,
        **{f"without_{k}": spaced[spaced != k] for k in spaced},
    }


def scores(z, pred, index, clean=False):
    truth = z["daily"][index]
    mask = np.isfinite(truth) & np.isfinite(
        np.stack(list(pred.values()))[:, index]
    ).all(0)
    if clean:
        mask &= z["clean"][index]
    out = {}
    for tag, w in LEADS.items():
        ok = mask[:, w]
        ticks = z["dates"][index, w][ok]
        unique, m, counts = np.unique(ticks, return_inverse=True, return_counts=True)
        if not len(ticks):
            out[tag] = {"n": 0}
            continue
        rows = {}
        for k, v in pred.items():
            err = (v[index, w] - truth[:, w])[ok]
            squared = err * err
            rows[k] = {
                "rmse": np.sqrt(squared.mean()),
                "bias": err.mean(),
                "mae": abs(err).mean(),
                "date_rmse": np.sqrt(np.sum(squared / counts[m]) / len(unique)),
            }
        out[tag] = {"n": len(ticks), "dates": len(unique), "scores": rows}
    return out


def previous(y, matched):
    prev = read(f"overlap-{y}", FEATHER)["extension"]["spaced"]
    values = {}
    for tag, current in matched.items():
        reference = prev["FRA_" + tag]
        for k in ("mean", "hold"):
            assert current["n"] == reference[k]["n"]
            for key in ("rmse", "bias", "mae"):
                np.testing.assert_allclose(
                    current["scores"][k][key], reference[k][key], rtol=0, atol=1e-9
                )
        values[tag] = {k: v["rmse"] for k, v in reference.items()}
    return values


def describe(u):
    hot = u > THRESHOLD + 1e-10
    duration = hot.sum(-1)
    consecutive = (
        np.lib.stride_tricks.sliding_window_view(hot, 6, axis=-1).all(-1).any(-1)
    )
    return {
        "mean": u.mean(-1) > THRESHOLD + 1e-10,
        "hours": duration >= 6,
        "run": consecutive,
        "duration": duration,
        "degree": np.maximum(u - THRESHOLD, 0.0).sum(-1),
    }


def alerts(z, hourly, index, offset=0.0, clean=False):
    obs = z["hours"][index]
    ok = np.isfinite(obs).all(-1) & np.isfinite(
        np.stack(list(hourly.values()))[:, index]
    ).all((0, 3))
    if clean:
        ok &= z["clean"][index]
    dates = z["dates"][index][ok]
    truth = describe(obs[ok] + offset)
    out = {"n": len(dates), "dates": len(np.unique(dates)), "events": {}, "scores": {}}
    for k in ("mean", "hours", "run"):
        out["events"][k] = {
            "n": truth[k].sum(),
            "dates": np.unique(dates[truth[k]]).size,
        }
    for name, v in hourly.items():
        h = describe(v[index][ok])
        result = {}
        for k in ("mean", "hours", "run"):
            result[k] = {
                "miss": (truth[k] & ~h[k]).sum(),
                "false": (~truth[k] & h[k]).sum(),
            }
        for k in ("duration", "degree"):
            result[k] = {
                "mae": abs(h[k] - truth[k]).mean(),
                "bias": (h[k] - truth[k]).mean(),
            }
        out["scores"][name] = result
    return out
