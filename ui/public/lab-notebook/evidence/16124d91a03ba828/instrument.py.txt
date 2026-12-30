"""Blindly stress one temperature at a time. No changes to the observation database."""

from pathlib import Path
import json
import sqlite3
from statistics import mean
import sys
import warnings
import numpy as np
from clock_scores import ARCHIVE, digest, HOUR, DT, SITES, KEYS, metric, readings
from sky import CONTROL

NAMES = ("hold", "screen", "median", "cap")
PERTURB = (0.0, 0.3, -0.3, 1.0, -1.0)


def prepare(past):
    assert past.ndim == 2 and past.shape[1] == 100 and np.isfinite(past[:, -3:]).all()
    step = np.diff(past, axis=1)
    assert np.all(np.isfinite(step).sum(axis=1) >= 70)
    middle = np.nanmedian(step, axis=1)
    mad = np.nanmedian(abs(step - middle[:, None]), axis=1)
    # A completely flat source has no measured step size.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        size = np.nanmedian(np.where(step == 0.0, np.nan, abs(step)), axis=1)
    spread = np.maximum(1.4826 * mad, np.nan_to_num(size))
    return middle, spread


def estimates(past, now, typical, spread):
    expected = past[:, -1] + typical
    jump = now - expected
    limit = 6 * spread
    flag = (spread > 0) & (abs(jump) > limit)
    return dict(
        hold=now,
        screen=np.where(flag, expected, now),
        median=np.median(np.column_stack((past[:, -3:], now)), axis=1),
        cap=np.where(flag, expected + np.clip(jump, -limit, limit), now),
    ), flag


def scan(clock):
    # Entries 0..99 precede issue, entry 100 is issue or later for each step.
    box = np.lib.stride_tricks.sliding_window_view(clock, 103)
    usable = (np.isfinite(box[:, :100]).sum(axis=1) >= 80) & (
        np.isfinite(np.diff(box[:, :100])).sum(axis=1) >= 70
    )
    usable &= np.isfinite(box[:, 97:]).all(axis=1)
    matrix = box[usable]
    if not len(matrix):
        return {}, len(box)
    past = matrix[:, :100]
    centre, spread = prepare(past)
    first = matrix[:, 101]
    two = matrix[:, 101:].mean(axis=1)
    results = {}
    for change in PERTURB:
        pred, flag = estimates(past, matrix[:, 100] + change, centre, spread)
        out = results[str(change)] = dict(
            n=len(matrix),
            flagged=int(flag.sum()),
            zero_scale=int((spread == 0).sum()),
            affected={},
        )
        for target, y in (("one", first), ("two", two), ("front", two + change)):
            errors = {n: v - y for n, v in pred.items()}
            out[target] = {k: metric(v) for k, v in errors.items()}
            if target == "two" and flag.any():
                out["affected"] = {k: metric(v[flag]) for k, v in errors.items()}
                out["harm"] = int(
                    (abs(errors["screen"][flag]) > abs(errors["hold"][flag])).sum()
                )
    return results, len(box)


def summarize(cases, amount):
    a = {
        k: {s: r["scores"][amount] for s, r in l.items() if r["scores"]}
        for k, l in cases.items()
    }
    raw = [r for w in a.values() for r in w.values()]
    out = {key: sum(r[key] for r in raw) for key in ("n", "flagged", "zero_scale")}
    out["harm"] = sum(r.get("harm", 0) for r in raw)
    out["changed_rmse"] = {
        n: (
            sum(
                r["flagged"] * r["affected"][n]["rmse"] ** 2
                for r in raw
                if r["flagged"]
            )
            / out["flagged"]
        )
        ** 0.5
        if out["flagged"]
        else None
        for n in NAMES
    }
    for group in ("one", "two", "front"):
        for stat in ("rmse", "mae"):

            def avg(records):
                return {m: mean(r[group][m][stat] for r in records) for m in NAMES}

            starts = {k: avg(v.values()) for k, v in a.items() if v}
            sites = {s: avg([v[s] for v in a.values() if s in v]) for s in SITES}
            out[group + "_" + stat] = dict(
                sites=sites,
                starts=starts,
                equal={m: mean(v[m] for v in starts.values()) for m in NAMES},
            )
    return out


def study(archive):
    assert digest(archive) == ARCHIVE
    cases = {}
    control = json.loads(CONTROL.read_bytes())["issues"]
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    for key in KEYS:
        meta = control[key]["meta"]
        origin = meta["issue"]
        first = origin - 25 * HOUR
        stop = origin + int(meta["supported_h"] * HOUR)
        data = cases[key] = {}
        for site in SITES:
            series = readings(db, site, first, stop)
            timeline = np.full(1 + (stop - first) // DT, np.nan)
            for stamp, row in series.items():
                timeline[(stamp - first) // DT] = row[0]
            scores, n = scan(timeline)
            data[site] = dict(possible=n, scores=scores)
    db.close()
    summary = {str(x): summarize(cases, str(x)) for x in PERTURB}
    clean = summary["0.0"]
    guards = {}
    for name in NAMES[1:]:

        def worst(m):
            return max(summary[k]["two_rmse"]["equal"][m] for k in ("1.0", "-1.0"))

        group = [clean[k] for k in ("one_rmse", "two_rmse")]
        ratio = max(v[name] / v["hold"] for g in group for v in g["sites"].values())
        overall = max(g["equal"][name] / g["equal"]["hold"] for g in group)
        severe = worst(name) / worst("hold")
        guards[name] = dict(
            worst_station=ratio,
            overall=overall,
            isolated=severe,
            passed=severe <= 0.5 and ratio <= 1.05 and overall <= 1.0,
        )
    return dict(summary=summary, checks=guards, cases=cases)


if __name__ == "__main__":
    print(json.dumps(study(Path(sys.argv[1])), allow_nan=False, indent=2))
