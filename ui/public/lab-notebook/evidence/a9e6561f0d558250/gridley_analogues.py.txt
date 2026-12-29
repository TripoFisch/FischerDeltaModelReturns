"""Validate complete-day ranges and compare repeated flow-regime analogues."""

import sys

import numpy as np

from gridley_bench import cycle
from gridley_history import H, change, hourly, observed, past
from gridley_issued import groups, product
from gridley_sources import CFS, DATES, save, time0
from gridley_spread import aggregate, daily


def descriptors(hist):
    q, age = hist.last("GRL20")
    r, age_r = hist.last("THA85")
    x = hist.q["THA85"][-24:]
    if age is None or age_r is None or not np.isfinite(x).any():
        return None
    current = max(q, 10.0)
    slope = (r - x[np.where(np.isfinite(x))[0][0]]) / current
    day = (hist.start / H / 24) % 365.2425
    return np.array(
        [
            np.log(current),
            np.log(max(10.0, r)),
            slope,
            np.cos(day * 2.0 * np.pi / 365.2425),
            np.sin(day * 2.0 * np.pi / 365.2425),
        ]
    )


def candidates():
    values = []
    for key in ("2021", "2022", "2023"):
        t = hourly(key)[0]
        for start in t[24:-336:72]:
            history = past(key, int(start))
            desc = descriptors(history)
            if desc is None:
                continue
            q, age = history.last("GRL20")
            r, r_age = history.last("THA85")
            if max(age, r_age) > 1 or min(q, r) <= 0:
                continue
            y = daily(observed(key, start))
            idx = np.searchsorted(t, start) + 1
            future = daily(hourly(key)[1]["THA85"][idx : idx + 336])
            values.append((int(start), desc, q, y - q, future - r))
    assert all(s < 1704067200 for s, _, _, _, _ in values)
    return values


def interval(members, actual, q, center):
    lower, upper = np.quantile(members, [0.1, 0.9])
    width = upper - lower
    event = int(change(q, actual) != 0)
    probability = np.mean(change(q, members) != 0)
    return {
        "covered": int(lower <= actual <= upper),
        "width": width,
        "interval_score": width
        + 10.0 * max(0.0, lower - actual)
        + 10.0 * max(0.0, actual - upper),
        "brier": (probability - event) ** 2,
        "jump_probability": probability,
        "jump": event,
        "absolute_mean_shift": abs(members.mean() - center),
        "mean_abs_error": abs(members.mean() - actual),
        "above": int(actual > upper),
        "below": int(actual < lower),
    }


def error_overlap(actual, members):
    lo, hi = np.quantile(members, [0.1, 0.9])
    result = {}
    for name, L, U in (
        ("middle", lo, hi),
        ("extremes", np.min(members), np.max(members)),
    ):
        gap = max(0.0, L - actual, actual - U)
        match = {
            "exact": int(gap == 0.0),
            "half_cfs": int(gap <= CFS * 0.5),
            "distance": gap,
        }
        for p in (2, 5, 10):
            match[f"within_{p}"] = int(gap <= p * actual * 0.01)
        result[name] = match
    return result


def combine(records):
    if not records:
        return {"n": 0}
    result = {"n": len(records)}
    for name in records[0]:
        result[name] = {
            k: np.sum([r[name][k] for r in records]) for k in records[0][name]
        }
        result[name]["mean_distance"] = result[name].pop("distance") / len(records)
    return result


def verify(group, tag, library):
    row, prior = cycle(group, tag)
    q = row["base"]
    product_data = product(group, tag, "ensemble")
    ref = descriptors(prior)
    if not np.isfinite(product_data[0]).all() or ref is None:
        return [], [], {}
    t, x, qhist, obs, release = map(np.asarray, zip(*library, strict=True))
    ranks = np.argsort(np.linalg.norm(x - ref, axis=1), kind="stable")
    top = ranks[:12]
    chosen = np.sort(t[top])
    assert np.max(chosen) + 336 * H < time0(tag)
    meta = {
        "starts": chosen.tolist(),
        "nearest": np.min(np.linalg.norm(x - ref, axis=1)),
        "adjacent_overlaps": int((np.diff(chosen) < 336 * H).sum()),
        "stale_gridley_h": prior.last("GRL20")[1],
        "match_days": [],
    }
    estimates = daily(product_data[1:])
    values = []
    tolerances = []
    for i, (y, raw) in enumerate(zip(daily(row["y"]), estimates, strict=True)):
        if not np.isfinite(y) or not np.isfinite(raw).all():
            continue
        check = error_overlap(y, raw)
        tolerances.append(check)
        center = float(raw.mean())
        obs_ok = np.isfinite(obs[:, i])
        use = top[obs_ok[top] & np.isfinite(release[top, i])]
        if len(use) < 3:
            continue
        all_changes = obs[obs_ok, i]
        sampled = obs[use, i]
        scale = np.sqrt(max(q, 10.0) / np.maximum(qhist[use], 10.0))
        options = {
            "raw": raw,
            "all": center + np.r_[all_changes, -all_changes],
            "nearest": center + np.r_[sampled, -sampled],
            "scaled": center + np.r_[sampled * scale, -sampled * scale],
            "release": q + release[use, i],
        }
        meta["match_days"].append({"lead": i + 1, "valid": len(use)})
        values.append(
            (
                tag,
                i + 1,
                {
                    k: interval(np.maximum(v, 0.0), y, q, center)
                    for k, v in options.items()
                },
            )
        )
    return values, tolerances, meta


def analyze(group, lib):
    records = []
    ranges = []
    detail = {}
    for tag in DATES[group]:
        data, gap, info = verify(group, tag, lib)
        records.extend(data)
        ranges.extend(gap)
        detail[tag] = {
            "selection": info,
            "scores": aggregate(data),
            "sensitivity": combine(gap),
        }
    return {
        "library_count": len(lib),
        "cases": detail,
        "overall": aggregate(records),
        "overlap": combine(ranges),
        "by_day": {
            day: aggregate([x for x in records if x[1] == day]) for day in range(1, 15)
        },
    }


def main(mode):
    lib = candidates()
    for group in groups(mode):
        if group == "2023":
            continue
        z = analyze(group, lib)
        save("analogues-" + group, z)
        print(
            group,
            z["library_count"],
            z["overlap"].get("middle"),
            [
                (
                    k,
                    v["hits"],
                    round(float(v["width"]), 2),
                    round(float(v["interval_score"]), 1),
                )
                for k, v in z["overall"].items()
                if isinstance(v, dict)
            ],
        )


if __name__ == "__main__":
    main(sys.argv[1])
