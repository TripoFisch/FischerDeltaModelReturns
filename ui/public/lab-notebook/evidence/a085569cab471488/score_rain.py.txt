"""All comparisons use joint masks. Full 14 days and common NOAA days separate."""

import sys

import numpy as np

from archive_rain import DATES, IDS
from gauges_rain import read
from supply import CACHE, save


def masked_rmse(e):
    good = e[np.isfinite(e)]
    return float(np.sqrt(np.mean(good * good))) if len(good) else None


def absolute(e):
    good = e[np.isfinite(e)]
    return float(np.mean(abs(good))) if len(good) else None


def panel(q, y, cut):
    mask = np.isfinite(q) & np.isfinite(y)
    e = q - y
    count = int(mask.sum())
    if not count:
        return {"n": 0}
    obs = y[mask]
    issued = q[mask]
    return {
        "n": count,
        "mae": absolute(e),
        "rmse": masked_rmse(e),
        "bias": float(np.mean(issued - obs)),
        "p90": float(np.quantile(abs(issued - obs), 0.90)),
        "high": int(((y >= cut) & mask).sum()),
        "hits": int(((q >= cut) & (y >= cut) & mask).sum()),
        "false_positive": int(((q >= cut) & (y < cut) & mask).sum()),
    }


def point(q, y, mask, cut, flag):
    pred = np.where(mask, q, np.nan)
    obs = np.where(mask, y, np.nan)
    result = {
        "all": panel(pred, obs, cut),
        "w1": panel(pred[:, :7], obs[:, :7], cut),
        "w2": panel(pred[:, 7:], obs[:, 7:], cut),
        "d14": panel(pred[:, 13:], obs[:, 13:], cut),
    }
    result["sites"] = {
        site: panel(pred[:, :, j], obs[:, :, j], cut[j]) for j, site in enumerate(IDS)
    }
    result["by_day"] = [panel(pred[:, j], obs[:, j], cut) for j in range(14)]
    result["no_estimates"] = panel(pred, np.where(flag, np.nan, obs), cut)
    result["low"] = panel(pred, 0.95 * obs, cut)
    result["high"] = panel(pred, 1.05 * obs, cut)
    return result


def gate(p, r, full=True, only_bend=False):
    if not p["all"]["n"]:
        return ["empty"]
    errors = []
    for window in ["all", "w2"] if full else ["all"]:
        if not p[window]["n"]:
            errors.append(window + " missing")
        else:
            for metric in ("mae", "rmse"):
                if p[window][metric] >= r[window][metric]:
                    errors.append(window + " " + metric)
    if full and (not p["d14"]["n"] or p["d14"]["rmse"] > r["d14"]["rmse"]):
        errors.append("d14")
    if p["all"]["p90"] > r["all"]["p90"]:
        errors.append("p90")
    for s in ["BND"] if only_bend else IDS:
        if (
            not p["sites"][s]["n"]
            or p["sites"][s]["rmse"] > r["sites"][s]["rmse"] * 1.05
        ):
            errors.append(s)
    return errors


def bounds(intervals, y, mask, cut):
    def summarize(q, sel):
        lo = q[:, 0]
        hi = q[:, 1]
        take = sel & mask
        if not np.any(take):
            return {"n": 0}
        width = hi - lo
        err = np.maximum(lo - y, 0) + np.maximum(y - hi, 0)
        return {
            "n": int(take.sum()),
            "cover": float((err[take] == 0).mean()),
            "width": float(width[take].mean()),
            "score": float((width + 10 * err)[take].mean()),
        }

    day = np.arange(14)[None, :, None]
    sites = np.arange(4)[None, None, :]
    out = {}
    for k, q in intervals.items():
        out[k] = {
            "all": summarize(q, True),
            "w2": summarize(q, day >= 7),
            "d14": summarize(q, day == 13),
            "high": summarize(q, y >= cut),
            "sites": {s: summarize(q, sites == j) for j, s in enumerate(IDS)},
            "by_day": [summarize(q, day == h) for h in range(14)],
        }
    return out


def evaluate(group):
    with np.load(CACHE / (group + ".npz")) as file:
        q = dict(file)
    y = q.pop("observed")
    flag = q.pop("estimated")
    assert q.pop("issues").tolist() == DATES[group] and q.pop(
        "stations"
    ).tolist() == list(IDS)
    ranges = {name: q.pop(name) for name in list(q) if name.startswith("bounds")}
    cut = np.array(read("parameters")["high_water"])
    ref = ["hold", "prior", "NOAA-mean", "NOAA-median"]
    hydrology = [n for n in q if n.startswith(("route-", "adjust-"))]
    rain = [n for n in q if n.startswith("rain-")]
    shared = [n for n in q if n.startswith("hybrid-")]
    controls = [n for n in ref if n in q]
    # Save development and challenge tables separately. Simultaneous comparison
    # uses only cells supported by every forecast in that table.
    for tag, candidates in [
        ("routed", hydrology),
        ("independent", rain),
        ("shared", shared),
    ]:
        if not candidates:
            continue
        for common in (False, True):
            names = controls + candidates
            if common and "NOAA-det" not in q:
                continue
            if common:
                names = names + ["NOAA-det"]
            joint = np.isfinite(y)
            if common:
                joint[:, 9:] = False
            for n in names:
                joint &= np.isfinite(q[n])
            data = {}
            for n in names:
                if n.startswith("route-"):
                    continue
                data[n] = point(q[n], y, joint, cut, flag)
            if tag == "routed":
                for n in controls + candidates + (["NOAA-det"] if common else []):
                    only = joint.copy()
                    only[:, :, :3] = False
                    data["bend-" + n] = point(q[n], y, only, cut, flag)
            tested = {}
            for n in candidates:
                key = "bend-" if n.startswith("route-") else ""
                baseline = controls + (["NOAA-det"] if common else [])
                tested[n] = {
                    r: gate(data[key + n], data[key + r], not common, bool(key))
                    for r in baseline
                }
            which = "nine" if common else "full"
            save(
                f"{tag}-{which}-{group}.json",
                {"controls": controls, "points": data, "failures": tested},
            )
    if ranges:
        mask = np.isfinite(y)
        specials = {
            n: q
            for n, q in ranges.items()
            if n in ["bounds-bracket", "bounds-disagreement"]
        }
        for k in specials:
            ranges.pop(k)
        for arr in ranges.values():
            assert not np.any(arr[:, 1] < arr[:, 0])
            mask &= np.isfinite(arr).all(1)
        save(f"intervals-{group}.json", bounds(ranges, y, mask, cut))
        if specials:
            shorter = mask.copy()
            for arr in specials.values():
                shorter &= np.isfinite(arr).all(1)
            save(
                f"intervals-weather-{group}.json",
                bounds(specials | ranges, y, shorter, cut),
            )
    events = {}
    for i, d in enumerate(DATES[group]):
        issue = {}
        for j, site in enumerate(IDS):
            tally = issue[site] = {}
            for name, series in ({"truth": y} | q).items():
                a = series[i, :, j]
                if not np.isfinite(a).all():
                    continue
                tally[name] = {
                    "peak_day": int(np.argmax(a) + 1),
                    "high": int((a >= cut[j]).sum()),
                    "peak": float(a.max()),
                    "volume_Mm3": float(a.sum() * 86400 / 1e6),
                }
        events[d] = issue
    save("events-" + group + ".json", events)


if __name__ == "__main__":
    evaluate(sys.argv[1])
