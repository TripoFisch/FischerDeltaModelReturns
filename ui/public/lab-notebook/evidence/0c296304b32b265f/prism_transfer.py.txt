"""Preserve the signed mean and every flow direction while testing tidal excursion.

At a velocity meter, the calculation estimates an excursion per unit area.
At a section with discharge it represents volume over a fixed time interval.
Only a previous paired history supplies the observed excursion ratio.
"""

import json
from pathlib import Path

import numpy as np

from current_transfer import events, score

HERE = Path(__file__).resolve().parent


def gross(q):
    """Mean of each directional magnitude over the full regular clock."""
    return float(np.maximum(q, 0).mean()), float(np.maximum(-q, 0).mean())


def adjust(obs_hist, model_hist, future):
    """Return the transformed fixed-window prediction and its inventory receipt.

    All inputs are signed values sampled at the same regular interval. Missing
    history is paired before estimation. No observations after issue are needed.
    A zero observed excursion cannot be achieved with strict sign preservation,
    so that case and histories without both directions leave the series alone.
    """
    obs = np.asarray(obs_hist, float)
    mod = np.asarray(model_hist, float)
    q = np.asarray(future, float)
    if obs.ndim != 1 or mod.shape != obs.shape or q.ndim != 1 or not q.size:
        raise ValueError("expected paired history and a nonempty future series")
    if not np.isfinite(q).all():
        raise ValueError("net transport needs a complete modeled future")
    good = np.isfinite(obs) & np.isfinite(mod)
    p, n = gross(q)
    result = q.copy()
    info = {
        "history_pairs": int(good.sum()),
        "history_size": len(obs),
        "future_positive": p,
        "future_negative": n,
        "before_mean": float(q.mean()),
        "applied": False,
        "positive_factor": 1.0,
        "negative_factor": 1.0,
    }
    if not good.any() or good.mean() < 0.75:
        info["reason"] = "insufficient paired history"
    else:
        op, on = gross(obs[good])
        mp, mn = gross(mod[good])
        info.update(observed_gross=[op, on], modeled_gross=[mp, mn])
        if min(mp, mn, op, on) <= 0:
            info["reason"] = "no paired two-way excursion in history"
        elif min(p, n) <= 0:
            info["reason"] = "no reversing transport in the model horizon"
        else:
            ratio = min(op, on) / min(mp, mn)
            # The reversible part occurs once in each direction. Allocate
            # the remainder in the direction of the original net flow.
            excursion = ratio * min(p, n)
            up = (max(p - n, 0.0) + excursion) / p
            down = (max(n - p, 0.0) + excursion) / n
            result[q > 0] *= up
            result[q < 0] *= down
            info.update(
                applied=True, ratio=ratio, positive_factor=up, negative_factor=down
            )
    scale = max(1.0, p + n)
    np.testing.assert_allclose(result.mean(), q.mean(), rtol=0, atol=1e-12 * scale)
    np.testing.assert_array_equal(np.sign(result), np.sign(q))
    if not np.isfinite(result).all():
        raise ValueError("invalid transformed current")
    info.update(
        after_mean=float(result.mean()),
        mean_error=float(result.mean() - q.mean()),
        after_gross=list(gross(result)),
        signs_preserved=True,
    )
    return result, info


def matched(t, obs, pred):
    """Mirror the phase benchmark's nearest unused same-direction pairs."""
    mask = np.isfinite(obs) & np.isfinite(pred)
    truth = events(t, np.where(mask, obs, np.nan))
    modeled = events(t, np.where(mask, pred, np.nan))
    choices = sorted(
        (abs(a - b), i, j)
        for i, (a, u) in enumerate(truth)
        for j, (b, v) in enumerate(modeled)
        if u == v and abs(a - b) <= 10800
    )
    used = set()
    pairs = {}
    for _, i, j in choices:
        if i not in pairs and j not in used:
            pairs[i] = j
            used.add(j)
    return pairs, modeled


def compare(path):
    with np.load(path, allow_pickle=False) as data:
        t, raw, actual = data["t"], data["raw"], data["actual"]
        issue = int(data["issue"].item())
    hist = (t > issue - 48 * 3600) & (t <= issue)
    target = (t > issue) & (t <= issue + 5 * 86400)
    if not (hist.sum() == 576 and target.sum() == 1440 and np.all(np.diff(t) == 300)):
        raise ValueError("expected the original NY 48-hour history and 5-day horizon")
    x, y, times = raw[target], actual[target], t[target]
    revised, receipt = adjust(actual[hist], raw[hist], x)
    base = score(times, y, x)
    candidate = score(times, y, revised)
    a, e0 = matched(times, y, x)
    b, e1 = matched(times, y, revised)
    assert len(a) == base["matched"] and len(b) == candidate["matched"]
    assert (
        base["pairs"] == candidate["pairs"]
        and base["wrong_sign"] == candidate["wrong_sign"]
    )
    assert [d for _, d in e0] == [d for _, d in e1]
    # An unchanged sign sequence retains the crossing bracket. Unequal
    # sign factors can still change the interpolated instant inside it.
    indices = set(a.values()) | set(b.values())
    movement = [abs(e1[j][0] - e0[j][0]) / 60 for j in indices]
    shift = max(movement, default=None)
    safe = bool(
        a
        and a == b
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
        "same_matches": a == b,
        "timing_safe": safe,
        "loss_within_limit": bounded,
    }


def test_sign_mean_and_reversible_volume():
    for net in (1, -1):
        q = net * np.array([1.0, 3.0, -1.0, -2.0, 0.0])
        for ratio in (0.5, 1.0, 2.0):
            changed, info = adjust(q * ratio, q, q)
            np.testing.assert_array_equal(np.sign(changed), np.sign(q))
            np.testing.assert_allclose(changed.mean(), q.mean(), atol=1e-12)
            np.testing.assert_allclose(min(gross(changed)), ratio * min(gross(q)))
            assert info["applied"] and changed[-1] == 0


def test_steady_and_zero():
    tide = np.array([-1.0, 1.0, -2.0, 2.0])
    for fixed in (np.zeros(4), np.ones(4), -np.ones(4)):
        for obs, mod, future in (
            (tide, tide, fixed),
            (fixed, tide, tide),
            (tide, fixed, tide),
        ):
            changed, info = adjust(obs, mod, future)
            np.testing.assert_array_equal(changed, future)
            assert not info["applied"]


def run():
    test_sign_mean_and_reversible_volume()
    test_steady_and_zero()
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
    (HERE / "prism-transfer.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
