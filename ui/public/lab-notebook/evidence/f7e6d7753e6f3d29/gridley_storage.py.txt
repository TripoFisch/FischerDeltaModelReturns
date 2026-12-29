"""Water-volume feasibility experiments. Total storage is not flood-control space."""

import sys

import numpy as np

from gridley_history import (
    CAP_AFTER,
    CAP_BEFORE,
    TARGET,
    TRANSITION,
    hourly,
    observed,
    past,
)
from gridley_issued import groups
from gridley_metrics import matched, mini, point, scalar
from gridley_predict import SOURCES, raw
from gridley_release import catchment
from gridley_sources import DATES, H, read, save, time0


def survey(t, policy, civil):
    if policy == "old":
        return CAP_BEFORE
    if policy == "new":
        return CAP_AFTER
    if policy == "dated":
        return CAP_BEFORE if t < TRANSITION - H * int(civil) else CAP_AFTER
    if policy == "calendar":
        return CAP_BEFORE if t < TRANSITION - H else CAP_AFTER
    raise ValueError(policy)


def crosses(begin, end):
    return begin <= TRANSITION and end >= TRANSITION - H


def flagged(v):
    flags = []
    for i in range(1, len(v)):
        if not np.isfinite(v[i - 1 : i + 1]).all():
            continue
        dv = abs(v[i] - v[i - 1])
        if dv < 0.01 * CAP_AFTER:
            continue
        prior = np.abs(np.diff(v[max(i - 169, 0) : i]))
        if np.isfinite(prior).sum() >= 24 and dv > 10.0 * np.nanmedian(prior):
            flags.append(i)
    return flags


def launch(h, path):
    v, age = h.last("ORO15")
    release, delay = h.last("THA85")
    rec = {"storage_age": age, "release_age": delay}
    if (
        age is None
        or age > 24
        or delay is None
        or delay > 24
        or not np.isfinite(path[0])
    ):
        return None, rec
    when = h.start - age * H
    t0 = when - 24 * H
    earlier = h.value("ORO15", age + 24)
    pulse = (v - earlier) / (24 * H)
    recent = h.q["THA85"][-24:]
    observed_release = (
        float(np.nanmean(recent)) if np.isfinite(recent).sum() >= 12 else np.nan
    )
    loss = path[0] - observed_release - pulse
    dated = survey(when, "dated", h.civil)
    calendar = survey(when, "calendar", h.civil)
    flags = flagged(h.q["ORO15"])
    within = any(t0 < h.t[i] <= when for i in flags)
    revise = crosses(t0, when)
    safe = np.isfinite(loss) and not revise and not within
    # A single issued point approximates earlier inflow only in the
    # optional diagnostic. It is never measured gate or diversion data.
    rec.update(
        {
            "stamp": when,
            "volume_m3": v,
            "dated_capacity": dated,
            "calendar_capacity": calendar,
            "crosses": revise,
            "suspected_step": within,
            "change_proxy_m3_s": scalar(pulse),
            "unguarded_loss_proxy_m3_s": scalar(loss),
            "residual_used": bool(safe),
        }
    )
    return (v, when, release, loss if safe else 0.0), rec


def operate(v, cap, r, supply, advance):
    # Preserve any initial volume exceeding an approximate survey limit.
    # No synthetic discharge of that initial amount is authorized.
    ceiling = max(cap, v)
    initial = v
    net = np.asarray(supply, dtype=float)
    assert np.min(net) >= 0
    scheduled = []
    residual = 0.0
    extra = 0.0
    minimum = v
    for j, x in enumerate(net):
        k = min(len(net) - j, 24 if advance else 1)
        future = (v - ceiling + np.cumsum(net[j : j + k] - r) * H) / (
            H * np.arange(1, k + 1)
        )
        required = max(0.0, np.max(future))
        actual = min(v / H + x, r + required)
        before = v
        v = v + (x - actual) * H
        assert v >= -1.0e-4 and v <= ceiling + 0.001 and actual >= 0
        minimum = min(minimum, v)
        extra += max(0.0, actual - r) * H
        residual = max(residual, abs(v - before - (x - actual) * H))
        scheduled.append(actual)
    release = np.asarray(scheduled)
    full = abs(v - initial - H * np.sum(net - release))
    assert max(residual, full) < 0.02
    return release, {
        "starting_above_m3": max(0.0, initial - cap),
        "minimum_storage_m3": minimum,
        "end_storage_m3": v,
        "extra_million_m3": extra / 1.0e6,
        "balance_error_m3": max(full, residual),
        "increased_hours": int(sum(release > r + 1.0e-6)),
    }


def hydro(history, path, d):
    info, rec = launch(history, path)
    if info is None:
        return {}, rec
    v, when, release, loss = info
    n = int(np.isfinite(path[1:]).sum())
    if n < 1:
        return {}, rec
    inflow = path[1 : 1 + n]
    assert np.isfinite(inflow).all()
    routed = catchment(history, d)["three"]
    curves = {"pulse": np.where(TARGET <= n, routed, np.nan)}
    resolution = {}
    for policy in ("dated", "calendar", "old", "new"):
        cap = survey(when, policy, history.civil)
        for estimate, removal in (("raw", 0.0), ("corrected", loss)):
            supply = np.maximum(0.0, inflow - removal)
            for lead in (False, True):
                rule = "advance" if lead else "immediate"
                name = f"{policy}_{estimate}_{rule}"
                q, budget = operate(v, cap, release, supply, lead)
                pred = routed.copy()
                if n > 3:
                    pred[3:n] += q[: n - 3] - release
                pred[n:] = np.nan
                budget["adjusted_below_zero"] = int((pred < 0.0).sum())
                curves[name] = np.maximum(0.0, pred)
                resolution[name] = budget
    rec["response"] = resolution
    return curves, rec


def diagnose(group, tag, source):
    t, q, _, _ = hourly(group)
    ix = np.searchsorted(t, time0(tag) + np.arange(337) * H)
    assert len(t) > ix[-1]
    v = q["ORO15"][ix]
    r = q["THA85"][ix[1:]]
    x = raw(group, tag, source, "ORDC1")[1:]
    return point(x - r - np.diff(v) / H)


def sample(group, tag, source, opts=None):
    k = time0(tag)
    prior = past(group, k, **(opts or {}))
    d = read("kernels")
    q, _ = prior.last("GRL20")
    p = raw(group, tag, source, "ORDC1")
    curves, info = hydro(prior, p, d)
    result = {
        "start": tag,
        "f": curves,
        "y": observed(group, k, prior.civil),
        "base": q,
    }
    return result, info


def scores(group, source):
    rows = []
    info = {}
    for tag in DATES[group]:
        row, notes = sample(group, tag, source)
        notes["future_residual_only"] = diagnose(group, tag, source)
        info[tag] = notes
        if row["f"]:
            rows.append(row)
    if not rows:
        return {"notes": info, "support": 0}
    names = list(rows[0]["f"])
    pairs = matched(rows, names)
    return {
        "notes": info,
        "support": len(rows),
        "scores": pairs,
        "cases": {r["start"]: mini([r], names, ("all", "day14")) for r in rows},
    }


def main(mode):
    for group in groups(mode):
        results = {source: scores(group, source) for source in SOURCES}
        signals = {}
        for civil in (False, True):
            t, q, _, _ = hourly(group, civil)
            v = q["ORO15"]
            signals[str(civil)] = [
                {
                    "time": int(t[i]),
                    "v": v[i],
                    "previous": v[i - 1],
                    "equivalent_m3_s": float((v[i] - v[i - 1]) / H),
                }
                for i in flagged(v)
            ]
        results["signal"] = signals
        save("storage-" + group, results)
        print(
            group,
            signals,
            [(k, z["support"]) for k, z in results.items() if k != "signal"],
        )


if __name__ == "__main__":
    main(sys.argv[1])
