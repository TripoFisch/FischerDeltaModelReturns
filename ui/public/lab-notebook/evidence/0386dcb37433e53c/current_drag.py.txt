"""Cross-estuary test of unresolved resistance in a signed current estimate.

Given the unmodified modeled current, the exact decay over one exposure to
quadratic drag is u/(1+k|u|). The 48-hour history estimates an effective k
in reciprocal input units. This is a station operator, not an estimate of
bed roughness. No revised current is routed into hydraulic or tracer states.
"""

import json
from pathlib import Path

import numpy as np

from current_transfer import score
from prism_transfer import gross, matched

HERE = Path(__file__).resolve().parent


def damp(q, k):
    """One step of du/dt = -c |u|u with exposure k = c times duration."""
    return q / (1.0 + k * np.abs(q))


def exposure(model, energy):
    """Solve the monotone historical mean-square equation without a search grid."""
    # Each damped speed is smaller than 1/k. At the upper bracket its
    # mean square therefore cannot exceed the measured target.
    lo, hi = 0.0, 1.0 / np.sqrt(energy)
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if np.mean(damp(model, mid) ** 2) > energy:
            lo = mid
        else:
            hi = mid
    return float(0.5 * (lo + hi))


def adjust(obs_hist, model_hist, future):
    """Return a corrected prediction and the energy and transport receipt.

    Supply a paired 48-hour measured and modeled history followed by a
    fixed five-day modeled horizon. All arrays use one equally spaced clock
    and the same signed units. Do not include future measurements.
    """
    y = np.asarray(obs_hist, dtype=float)
    x = np.asarray(model_hist, dtype=float)
    q = np.asarray(future, dtype=float)
    if y.ndim != 1 or x.shape != y.shape or q.ndim != 1 or not q.size:
        raise ValueError("expected aligned history and a nonempty model horizon")
    if not np.isfinite(q).all():
        raise ValueError("net transport requires a complete modeled future")
    ok = np.isfinite(x) & np.isfinite(y)
    p, n = gross(q)
    corrected = q.copy()
    log = {
        "applied": False,
        "pairs": int(ok.sum()),
        "history_size": len(y),
        "before_mean": float(q.mean()),
        "before_gross": [p, n],
        "k": 0.0,
        "positive_factor": 1.0,
        "negative_factor": 1.0,
    }
    if not ok.any() or ok.mean() < 0.75:
        log["reason"] = "insufficient paired history"
    elif min(p, n) <= 0.0:
        log["reason"] = "no two-way transport in horizon"
    else:
        target = float(np.mean(y[ok] ** 2))
        original = float(np.mean(x[ok] ** 2))
        log.update(observed_mean_square=target, modeled_mean_square=original)
        if target <= 0:
            log["reason"] = "no measured energy"
        elif target >= original:
            log["reason"] = "no excess modeled energy"
        else:
            k = exposure(x[ok], target)
            fitted = float(np.mean(damp(x[ok], k) ** 2))
            np.testing.assert_allclose(fitted, target, rtol=1e-10, atol=1e-14)
            corrected = damp(q, k)
            pp, nn = gross(corrected)
            # Restore only the residual lost from one direction. Both
            # directions then lose exactly the same integrated magnitude.
            missing = (p - n) - (pp - nn)
            pos = 1.0 + max(0.0, missing) / pp
            neg = 1.0 + max(0.0, -missing) / nn
            corrected[q > 0] *= pos
            corrected[q < 0] *= neg
            log.update(
                applied=True,
                k=k,
                fitted_mean_square=fitted,
                positive_factor=pos,
                negative_factor=neg,
            )
    tolerance = 1e-12 * max(1.0, p + n)
    np.testing.assert_allclose(corrected.mean(), q.mean(), rtol=0, atol=tolerance)
    np.testing.assert_array_equal(np.sign(q), np.sign(corrected))
    after = gross(corrected)
    if after[0] > p + tolerance or after[1] > n + tolerance:
        raise ValueError("drag increased gross transport")
    log.update(
        after_mean=float(corrected.mean()),
        signs_preserved=True,
        after_gross=list(after),
        mean_error=float(corrected.mean() - q.mean()),
    )
    return corrected, log


def compare(path):
    """Use the identical archived clocks, signs and crossing tests as the prism trial."""
    with np.load(path, allow_pickle=False) as data:
        t, raw, actual = data["t"], data["raw"], data["actual"]
        issue = int(data["issue"].item())
    history = (t > issue - 48 * 3600) & (t <= issue)
    future = (t > issue) & (t <= issue + 5 * 86400)
    if not (
        history.sum() == 576 and future.sum() == 1440 and np.all(np.diff(t) == 300)
    ):
        raise ValueError("expected the original NY history and forecast")
    x, y, times = raw[future], actual[future], t[future]
    revised, receipt = adjust(actual[history], raw[history], x)
    base = score(times, y, x)
    candidate = score(times, y, revised)
    old, old_events = matched(times, y, x)
    new, new_events = matched(times, y, revised)
    assert len(old) == base["matched"] and len(new) == candidate["matched"]
    assert base["pairs"] == candidate["pairs"]
    assert base["wrong_sign"] == candidate["wrong_sign"]
    assert [d for _, d in old_events] == [d for _, d in new_events]
    indices = set(old.values()) | set(new.values())
    shift = max(
        (float(abs(old_events[j][0] - new_events[j][0]) / 60) for j in indices),
        default=None,
    )
    safe = bool(
        old
        and old == new
        and shift <= 5 + 1e-9
        and candidate["median_abs_minutes"] <= base["median_abs_minutes"] + 1 + 1e-9
    )
    gains = {m: candidate[m] < base[m] for m in ("rmse", "mae")}
    bounded = all(candidate[m] <= 1.05 * base[m] for m in gains)
    return {
        "issue": issue,
        "end": int(times[-1]),
        "estimate": receipt,
        "raw": base,
        "adjusted": candidate,
        "improved": gains,
        "max_crossing_move_minutes": shift,
        "same_matches": old == new,
        "timing_safe": safe,
        "loss_within_limit": bounded,
    }


def test_shape_and_sign():
    q = np.array([0.0, 0.5, 1.5, 2.0, -0.5, -1.5])
    for x in (q, -q):
        changed, info = adjust(damp(x, 0.75), x, x)
        np.testing.assert_allclose(info["k"], 0.75, atol=1e-12)
        np.testing.assert_allclose(x.mean(), changed.mean(), atol=1e-12)
        np.testing.assert_array_equal(np.sign(x), np.sign(changed))
        # The within-direction gain must fall as speed increases.
        assert changed[3] / x[3] < changed[1] / x[1]
        assert changed[5] / x[5] < changed[4] / x[4]
        assert changed[0] == 0.0


def test_neutral_and_missing():
    tide = np.array([-1.0, 1.0, -2.0, 2.0])
    for obs, mod, q in (
        (tide, tide, tide),
        (tide * 2, tide, tide),
        (np.zeros_like(tide), tide, tide),
        (np.array([np.nan, np.nan, 1.0, -1.0]), tide, tide),
        (tide / 2, tide, np.zeros_like(tide)),
        (tide / 2, tide, np.ones_like(tide)),
        (tide / 2, tide, -np.ones_like(tide)),
    ):
        revised, info = adjust(obs, mod, q)
        assert not info["applied"]
        np.testing.assert_array_equal(revised, q)


def run():
    test_shape_and_sign()
    test_neutral_and_missing()
    rows = {
        f"{w}-{s}": compare(HERE / f"current-{w}-{s}.npz")
        for w in ("oct", "dec")
        for s in ("n06010", "n07010")
    }
    wins = {
        m: sum(row["improved"][m] for row in rows.values()) for m in ("rmse", "mae")
    }
    both = sum(all(row["improved"].values()) for row in rows.values())
    safe = all(
        row["timing_safe"]
        and row["loss_within_limit"]
        and row["estimate"]["signs_preserved"]
        for row in rows.values()
    )
    return {
        "windows": rows,
        "wins": wins,
        "both_better": both,
        "safe": safe,
        "pass": safe and both > len(rows) / 2,
    }


if __name__ == "__main__":
    report = run()
    (HERE / "drag-transfer.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
