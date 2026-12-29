"""Common reversal detector for signed currents. Positive means flooding."""

import numpy as np

from observation import iso

M2 = 12.420601 * 60
DIRECTIONS = {"flood": 1, "ebb": -1}


def layers(x):
    """Split the sampled bin column by thickness, half weight on an odd center."""
    n = x.shape[1]
    assert n >= 4
    wt = np.clip(n / 2 - np.arange(n), 0.0, 1.0) / (n / 2)
    # All support must be present. A NaN on either side masks both.
    lo = x @ wt
    hi = x @ wt[::-1]
    return np.column_stack([lo, hi])


def paired(x, mode="bands"):
    assert x.shape[1] >= 5
    full = layers(x)
    if mode == "halves":
        return full
    if mode == "bands":
        r = np.column_stack([x[:, :2].mean(1), x[:, -2:].mean(1)])
    elif mode == "inner":
        r = np.column_stack([x[:, 1:3].mean(1), x[:, -3:-1].mean(1)])
    else:
        raise ValueError(mode)
    r[~np.isfinite(full).all(1)] = np.nan
    return r


def finite(x):
    return np.isfinite(x).all(1)


def crossing(t, y, cut=0.02):
    """Require stable sign for two samples on both sides of a direct crossing.

    Local magnitude confirmation can look farther than the immediate samples,
    but never across a gap or a direction change. Never interpolate an outage.
    """
    step = int(np.median(np.diff(t)))
    assert np.all(abs(np.diff(t) - step) <= 1)
    width = max(2, int(30 // step) + 1)
    all_events = {k: [] for k in DIRECTIONS}
    for key, sign in DIRECTIONS.items():
        x = sign * y
        for i in np.flatnonzero((x[:-1] < 0) & (x[1:] >= 0)):
            if i < 1 or i + 2 >= len(x):
                continue
            if not (x[i - 1] < 0 and x[i + 2] > 0):
                continue
            old = x[max(0, i - width + 1) : i + 1][::-1]
            new = x[i + 1 : i + width + 1]
            old = old[: np.cumprod(old < 0).sum()]
            new = new[: np.cumprod(new >= 0).sum()]
            if min(len(old), len(new)) < 2 or min(-old.min(), new.max()) < cut:
                continue
            q = t[i] + (t[i + 1] - t[i]) * (-x[i]) / (x[i + 1] - x[i])
            all_events[key].append(float(q))
    return all_events


def match(t, center, all_times):
    # Reject a window with two possible events of the same direction, and
    # any match spanning multiple reference events on the duplicate side.
    pairs = []
    for c in center:
        hits = [[d for d in times if abs(c - d) <= 90] for times in all_times]
        if any(len(found) != 1 for found in hits):
            continue
        chosen = [d[0] for d in hits]
        if any(sum(abs(u - d) <= 90 for u in center) != 1 for d in chosen):
            continue
        pairs.append([c, *chosen])
    return pairs


def stats(x):
    if len(x) == 0:
        return None
    z = np.asarray(x)
    return {
        "n": len(z),
        "median": float(np.median(z)),
        "p10": float(np.percentile(z, 10)),
        "p90": float(np.percentile(z, 90)),
        "mean": float(z.mean()),
    }


def phase(t, x):
    # Compare M2 across simultaneous samples. Treat K1/P1 and S2/K2 as
    # unresolved families on this short record. Harmonics use all 28 days.
    period = np.array(
        [M2, 12 * 60, 12.658348 * 60, 23.93447 * 60, 25.81934 * 60, M2 / 2]
    )
    z = t - t[0]
    q = 2 * np.pi * z[:, None] / period
    a = np.column_stack([np.ones(len(t)), z / z[-1], np.cos(q), np.sin(q)])
    ok = finite(x)
    if ok.mean() < 0.8:
        return None
    co = np.linalg.lstsq(a[ok], x[ok], rcond=None)[0]
    ph = co[2] + 1j * co[2 + len(period)]
    return {
        "m2_bottom_lead_min": np.angle(ph[1] * ph[0].conjugate()) * M2 / (2 * np.pi),
        "amplitudes_m_s": abs(ph).tolist(),
        "rms_unexplained_m_s": np.sqrt(np.mean((x[ok] - a[ok] @ co) ** 2, 0)).tolist(),
    }


def score(t, mean, x, cut=0.02, record=False):
    step = int(t[1] - t[0])
    ok = finite(x) & np.isfinite(mean)
    mean = np.where(ok, mean, np.nan)
    x = np.where(ok[:, None], x, np.nan)
    lo, up = x.T
    opp = ((lo >= cut) & (up <= -cut)) | ((up >= cut) & (lo <= -cut))
    entire = {
        "expected": len(t),
        "valid": int(ok.sum()),
        "opposed": int(opp.sum()),
        "opposed_percent": 100 * opp.sum() / ok.sum() if ok.any() else None,
    }
    centers = crossing(t, mean, cut)
    a, b = crossing(t, lo, cut), crossing(t, up, cut)
    by = {}
    for key in DIRECTIONS:
        records = []
        near = np.zeros(len(t), bool)
        events = centers[key]
        matches = match(t, events, [a[key], b[key]])
        delays = []
        for c, p, q in matches:
            i, j = np.searchsorted(t, [min(c, p, q), max(c, p, q)])
            if not ok[max(0, i - 1) : j + 1].all():
                continue
            delays.append(q - p)
            if record:
                records.append([round(c - t[0], 4), round(p - c, 4), round(q - c, 4)])
        d = np.array(delays)
        # Single time stamps are separated by 'step'. A stringent timing
        # sensitivity allows either crossing to move a whole sample.
        hits = 0
        for c in events:
            local = np.abs(t - c) <= 30
            hits += int(opp[local].any())
            near |= local
        r = by[key] = {
            "mean_events": len(events),
            "lower_events": len(a[key]),
            "upper_events": len(b[key]),
            "matched": len(d),
            "lag_min": stats(delays),
            "lower_first": int((d > 0).sum()),
            "upper_first": int((d < 0).sum()),
            "over_two_intervals_lower": int((d > 2 * step).sum()),
            "over_two_intervals_upper": int((d < -2 * step).sum()),
            "events_with_opposition": hits,
            "valid_near": int((near & ok).sum()),
            "opposed_near": int((near & opp).sum()),
        }
        if record:
            r["matched_minutes"] = records
    return {"start_utc": iso(t[0]), "sample_min": step, "all": entire, "by": by}


def report(t, along, cross, extra=None):
    """Both arrays are bottom to top. The surface exclusion is upstream."""
    tests = {}
    for key, angle, cut, mode, stride, offset in [
        ("primary", 0, 0.02, "bands", 1, 0),
        ("minus10", -10, 0.02, "bands", 1, 0),
        ("plus10", 10, 0.02, "bands", 1, 0),
        ("wide", 0, 0.05, "bands", 1, 0),
        ("inner", 0, 0.02, "inner", 1, 0),
        ("halves", 0, 0.02, "halves", 1, 0),
        ("even", 0, 0.02, "bands", 2, 0),
        ("odd", 0, 0.02, "bands", 2, 1),
    ]:
        if angle == 0:
            z = along
        else:
            z = along * np.cos(np.radians(angle)) + cross * np.sin(np.radians(angle))
        mean = z.mean(1)
        pair = paired(z, mode)
        ind = slice(offset, None, stride)
        tests[key] = score(t[ind], mean[ind], pair[ind], cut, record=key == "primary")
        if key in ("primary", "halves"):
            tests[key]["phase"] = phase(t, pair)
    if extra is not None:
        tests["moving"] = score(t, extra.mean(1), extra)
    decision = {}
    for key in DIRECTIONS:
        r = tests["primary"]["by"][key]
        lag = r["lag_min"]
        agree = False
        if lag and lag["median"] != 0:
            leads = lag["median"] > 0
            agree = all(
                z["all"]["valid"] >= 0.8 * z["all"]["expected"]
                and z["by"][key]["matched"] >= 12
                and z["by"][key]["lag_min"]["median"] * lag["median"] > 0
                for k, z in tests.items()
                if k in ("primary", "minus10", "plus10", "even", "odd", "halves")
            )
            agree = (
                agree
                and abs(lag["median"]) > tests["primary"]["sample_min"]
                and (r["lower_first"] if leads else r["upper_first"]) * 3
                >= r["matched"] * 2
            )
        decision[key] = bool(agree)
    weeks = []
    for idx in np.split(np.arange(len(t)), [np.searchsorted(t, t[0] + 14 * 1440)]):
        weeks.append(score(t[idx], along[idx].mean(1), paired(along[idx])))
    return {"test": tests, "fortnights": weeks, "consistent": decision}


def synthetic():
    t = np.arange(0, 28 * 1440, 6)
    theta = 2 * np.pi / M2
    pair = np.column_stack([np.sin(theta * (t - 100)), np.sin(theta * (t - 120))])
    stats = score(t, pair.mean(1), pair)
    assert abs(phase(t, pair)["m2_bottom_lead_min"] - 20) < 1e-6
    for key in DIRECTIONS:
        r = stats["by"][key]
        assert r["matched"] > 45 and abs(r["lag_min"]["median"] - 20) < 0.01
        assert r["over_two_intervals_lower"] == r["matched"]
    missing = pair.copy()
    missing[14:23] = np.nan
    assert (
        score(t, missing.mean(1), missing)["by"]["flood"]["matched"]
        == stats["by"]["flood"]["matched"] - 1
    )
    for n in (5, 6, 7, 8):
        z = np.arange(n * 12).reshape(12, n)
        np.testing.assert_allclose(layers(z).mean(1), z.mean(1), atol=1e-12)
    return {
        "controlled_lead_min": 20,
        "matched_no_gap": stats["by"]["flood"]["matched"],
        "removed_gap_events": 1,
    }
