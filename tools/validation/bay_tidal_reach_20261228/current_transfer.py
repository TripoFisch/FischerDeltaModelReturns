"""Research-only current timing test on two New York tidal channels.

The paired series are historical replays. Rotating a fitted harmonic in a
station estimate does not change hydraulic discharge or advected tracer.
Positive observed current points along the documented local ebb bearing.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
M2_HOURS = 12.4206
OMEGA = 2 * np.pi / M2_HOURS
DAY = 86400
WINDOWS = {
    "oct": ("2026-10-08", "2026-10-24"),
    "dec": ("2026-12-09", "2026-12-25"),
}


def _clock(t):
    t = np.asarray(t, dtype=float)
    if t.ndim != 1 or len(t) < 2 or not np.isfinite(t).all():
        raise ValueError("expected a time axis of UTC seconds")
    dt = t[1] - t[0]
    if dt <= 0 or not np.all(np.diff(t) == dt):
        raise ValueError("use a regular clock with NaN for missing readings")
    return t, dt


def correction(t, model, past, cutoff):
    """Return adjusted values and a receipt. The issue sample is historical.

    The model and observations must use the same units, clock and sign.
    Supply past either aligned to the full clock or only through cutoff.
    Only the preceding 48 hours enter the phase fit. Pass the intended
    forecast interval after cutoff so the small incomplete-cycle mean of
    the proposed correction can be removed on that fixed interval.
    """
    t, dt = _clock(t)
    model = np.asarray(model, dtype=float)
    history = t <= cutoff
    future = ~history
    n = int(history.sum())
    past = np.asarray(past, dtype=float)
    if model.shape != t.shape or past.shape not in ((n,), t.shape):
        raise ValueError("model and past observations must align with time")
    if not n or not future.any() or t[n - 1] != cutoff:
        raise ValueError("issue must split the clock at an existing sample")
    y = past[:n]
    h = (t - cutoff) / 3600.0
    use = (h[:n] > -48) & np.isfinite(y) & np.isfinite(model[:n])
    receipt = {"pairs": int(use.sum()), "applied": False, "issue": int(cutoff)}
    result = model.copy()
    if use.sum() * dt < 0.75 * 48 * 3600:
        return result, dict(receipt, reason="insufficient paired history")
    x = h[:n][use]
    design = np.column_stack((np.ones(len(x)), x, np.cos(OMEGA * x), np.sin(OMEGA * x)))
    values = np.column_stack((model[:n][use], y[use]))
    coeff, _, rank, _ = np.linalg.lstsq(design, values, rcond=None)
    amp = np.hypot(coeff[2], coeff[3])
    if rank != 4 or np.any(amp <= 1e-12):
        return result, dict(receipt, reason="unresolved harmonic")
    # A cos(wt - phase) peaks at phase/w. A positive rotation delays the peak.
    modeled, measured = np.arctan2(coeff[3], coeff[2])
    unconstrained = np.angle(np.exp(1j * (measured - modeled)))
    turn = np.clip(unconstrained, -np.pi / 2, np.pi / 2)
    a = OMEGA * h[future] - modeled
    delta = amp[0] * (np.cos(a - turn) - np.cos(a))
    good = np.isfinite(model[future])
    if not good.any():
        return result, dict(receipt, reason="no model support in forecast")
    offset = float(np.mean(delta[good]))
    result[future] += delta - offset
    receipt.update(
        applied=True,
        raw_delay_minutes=float(unconstrained / OMEGA * 60),
        delay_minutes=float(turn / OMEGA * 60),
        model_amplitude=float(amp[0]),
        observed_amplitude=float(amp[1]),
        mean_removed=offset,
    )
    return result, receipt


def adjust(t, model, past, cutoff):
    """Correct just the forecast component of a signed current or discharge."""
    return correction(t, model, past, cutoff)[0]


def events(t, x):
    """Linearly interpolate a reversal supported by two samples either side."""
    s = np.sign(x)
    ok = (s[:-3] == s[1:-2]) & (s[1:-2] * s[2:-1] < 0) & (s[2:-1] == s[3:])
    idx = np.flatnonzero(ok) + 2
    v = x[idx - 1] / (x[idx - 1] - x[idx])
    seconds = t[idx - 1] + (t[idx] - t[idx - 1]) * v
    return list(zip(seconds, s[idx], strict=True))


def score(t, actual, prediction):
    """Use identical observation gaps in both crossing counts."""
    t, _ = _clock(t)
    actual = np.asarray(actual, float)
    prediction = np.asarray(prediction, float)
    ok = np.isfinite(actual) & np.isfinite(prediction)
    if not ok.any():
        return {"pairs": 0}
    obs = events(t, np.where(ok, actual, np.nan))
    mod = events(t, np.where(ok, prediction, np.nan))
    candidates = sorted(
        (abs(a - b), i, j)
        for i, (a, d) in enumerate(obs)
        for j, (b, e) in enumerate(mod)
        if d == e and abs(a - b) <= 3 * 3600
    )
    seen_obs, seen_mod = set(), set()
    minutes = []
    for _, i, j in candidates:
        if i not in seen_obs and j not in seen_mod:
            seen_obs.add(i)
            seen_mod.add(j)
            minutes.append(float((mod[j][0] - obs[i][0]) / 60))
    a, p = actual[ok], prediction[ok]
    err = p - a
    return {
        "pairs": len(a),
        "bias": float(err.mean()),
        "mae": float(np.abs(err).mean()),
        "rmse": float(np.sqrt(np.mean(err**2))),
        "sign_agreement": float(np.mean(p * a > 0)),
        "wrong_sign": int(np.sum(p * a < 0)),
        "zero_pairs": int(np.sum(p * a == 0)),
        "observed_events": len(obs),
        "predicted_events": len(mod),
        "matched": len(minutes),
        "missed": len(obs) - len(minutes),
        "extra": len(mod) - len(minutes),
        "median_signed_minutes": float(np.median(minutes)) if minutes else None,
        "median_abs_minutes": float(np.median(np.abs(minutes))) if minutes else None,
    }


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(window):
    # Lazy imports leave the phase calculation available in isolation.
    folder = HERE.parent / "scorecard_20261225"
    sys.path[:0] = [str(folder), str(folder / "second")]
    import kills
    from stage import interpolate
    from support import DATA, DB, stamp

    start, end = WINDOWS[window]
    params = {}
    if window == "oct":
        import october

        params.update(source=october.source, current_dir=october.DIR)
        files = [
            october.DIR / (site + ".json")
            for site in (
                "01302020",
                "01358000",
                "01378500",
                "01389500",
                "01391500",
                "01403060",
                "8516945",
                "8531680",
            )
        ]
    else:
        files = [DB]
    paths = {
        s: DATA / "second" / f"{s}.json"
        if window == "oct"
        else DATA / "more" / f"current{s}_{start.replace('-', '')}.json"
        for s in kills.SITES
    }
    receipt = {
        f.relative_to(DATA).as_posix(): digest(f) for f in [*files, *paths.values()]
    }
    clock = np.arange(stamp(start) + 300, stamp(end) + 1, 300)
    issue = stamp(start) + 4 * DAY
    keep = (clock > issue - 2 * DAY) & (clock <= issue + 5 * DAY)
    t = clock[keep]
    history = t <= issue
    forecast = ~history
    results = {}
    replay = kills.sample(False, window=(start, end), **params)
    for sid, item in replay.items():
        meta = item["meta"]
        # Fit from raw measurements available by issue. The historical
        # interpolator cannot borrow a post-issue bracket for the fit.
        records = json.loads(paths[sid].read_bytes())["data"]
        past = [
            (
                stamp(v["t"]),
                float(v["s"]) * 0.01 * np.cos(np.radians(float(v["d"]) - meta["ebb"])),
            )
            for v in records
            if v["s"]
            and v["d"]
            and int(v["b"]) == meta["bin"]
            and issue - 2 * DAY < stamp(v["t"]) <= issue
        ]
        hist = interpolate(past, t[history], max_gap=720)
        model = np.asarray(item["rows"])[:, 3][keep]
        adjusted, fit = correction(t, model, hist, issue)
        np.testing.assert_allclose(
            model[forecast].mean(), adjusted[forecast].mean(), atol=1e-12, rtol=0
        )
        actual = item["obs"][keep].copy()
        actual[history] = hist
        latest = max((row for row in past if row[0] > issue - 6 * 3600), default=None)
        pred = {"raw": model, "adjusted": adjusted}
        if latest is not None:
            pred["hold"] = np.full(len(t), latest[1])
        scores = {
            k: score(t[forecast], actual[forecast], v[forecast])
            for k, v in pred.items()
        }
        results[sid] = {
            "metadata": meta,
            "fit": fit,
            "last_reading": latest,
            "scores": scores,
        }
        np.savez_compressed(
            HERE / f"current-{window}-{sid}.npz",
            t=t,
            issue=issue,
            actual=actual,
            **pred,
        )
    return {
        "start": start,
        "end": end,
        "issue": issue,
        "scored_until": int(t[-1]),
        "units": "m/s",
        "files": receipt,
        "sites": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--windows", nargs="+", choices=list(WINDOWS), default=list(WINDOWS)
    )
    results = {k: run(k) for k in parser.parse_args().windows}
    (HERE / "current-transfer.json").write_text(
        json.dumps(results, indent=2, allow_nan=False, default=lambda v: v.item())
        + "\n",
        encoding="utf-8",
    )
