"""Dependence of the daily scores on repeated launch dates and isolated episodes."""

import sys

import numpy as np

from assess_feather import SPLIT, apply, repeat, years
from feather_data import SITES
from feather_inputs import DAY, read, save
from merge_feather import merged
from skill_feather import daily, exposures

LEAD = np.arange(1, 15)


def weighted(q, y, days, unique):
    diff = q - y
    valid = np.isfinite(diff)
    if not valid.any():
        return None
    # A different thermometer on the same date remains a separate target.
    design = np.broadcast_to(days[..., None] * 10 + np.arange(4), diff.shape)
    dates = design[valid]
    z = diff[valid]
    values, inv, count = np.unique(dates, return_counts=True, return_inverse=True)
    w = 1.0 / count[inv] if unique else np.ones(len(z))
    order = np.argsort(abs(z))
    w = w / w.sum()
    p90 = abs(z[order][np.searchsorted(w[order].cumsum(), 0.9)])
    return {
        "n": len(z),
        "dated": len(values),
        "rmse": np.sqrt(w @ (z * z)),
        "mae": w @ abs(z),
        "bias": w @ z,
        "p90": p90,
    }


def scores(days, z, paths, ix, detail):
    stamps = days[ix]
    subset = {k: v[ix] for k, v in paths.items()}
    target = z[ix]
    common = np.isfinite(target) & np.logical_and.reduce(
        [np.isfinite(v) for v in subset.values()]
    )
    target = np.where(common, target, np.nan)
    out = {}
    for name, site in (("all", None), *((k, i) for i, k in enumerate(SITES))):
        obs = target
        if site is not None:
            if not detail and name != "FRA":
                continue
            obs = np.where(np.arange(4) == site, obs, np.nan)
        for key, cut in (("all", 0), ("week2", 7), ("day14", 13)):
            for weight in (False, True) if detail else (False,):
                label = name + "_" + key + ("_by_date" if weight else "")
                out[label] = {
                    k: weighted(v[:, cut:], obs[:, cut:], stamps[:, cut:], weight)
                    for k, v in subset.items()
                }
    return out


def alarms(z, hours, daily_q, ix):
    common = z["clean"][ix] & np.logical_and.reduce(
        [np.isfinite(q[ix]) for q in daily_q.values()]
    )
    out = {}
    for site in ("all", "FRA"):
        mask = common if site == "all" else common & (np.arange(4) == 3)
        target = np.where(mask, z["daily"][ix], np.nan)
        hourly = np.where(mask[..., None], z["observed"][ix], np.nan)
        for delta in (-0.3, 0.0, 0.3):
            for limit in (17.5, 20.5):
                result = {}
                for k, q in daily_q.items():
                    a = exposures(hours[k][ix], hourly + delta, limit)
                    result[k] = {
                        "daily": daily(q[ix], target + delta, limit),
                        "six": a["six"],
                        "sustained": a["sustained"],
                        "hours": a["hours"],
                        "dose": a["degree_hours"],
                    }
                out[f"{site}_{limit}_{delta:+.1f}"] = result
    return out


def evaluate(y):
    sel = read("selection")["picked"]
    x, z, t, h, prior = apply(y, "main", sel)
    q, p = merged(x, "main")
    days = x["start"][:, None] // DAY + LEAD
    panel = {}
    for name, ix in {
        "entire": np.arange(43),
        "original": SPLIT["original"],
        "extension": SPLIT["extension"],
    }.items():
        d = {
            "hold": t["hold"],
            "mean": t["mean"],
            "physical": t[sel["daily"]],
            "paired": q,
        }
        hours = {
            "hold": np.broadcast_to(t["hold"][..., None], p.shape),
            "mean": repeat(x),
            "physical": h[sel["timing"]],
            "paired": p,
        }
        if name == "original":
            d["earlier"] = prior["blend"][:, :, 5:]
            hours["earlier"] = prior["profile"][:, :, 5:]
        nonoverlap = np.intersect1d(ix, SPLIT["nonoverlap"])
        assert len(np.unique(days[nonoverlap])) == 14 * len(nonoverlap)
        rows = {
            "all": scores(days, z["daily"], d, ix, True),
            "spaced": scores(days, z["daily"], d, nonoverlap, True),
            "alarms": alarms(z, hours, d, nonoverlap),
        }
        for j in nonoverlap:
            rows[f"without_{j}"] = scores(
                days, z["daily"], d, nonoverlap[nonoverlap != j], False
            )
        panel[name] = rows
        print(
            y,
            name,
            [
                (
                    key,
                    {
                        k: round(w["rmse"], 3) if w else None
                        for k, w in values["all_all"].items()
                    },
                )
                for key, values in rows.items()
                if key in ("all", "spaced")
            ],
        )
    save("overlap-" + str(y), panel)


if __name__ == "__main__":
    for y in years(sys.argv[1]):
        evaluate(y)
