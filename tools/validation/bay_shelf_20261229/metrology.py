"""Target-error bounds, pressure offset and instrument averaging sensitivities."""

from __future__ import annotations

import numpy as np
from support_strait import dump

from archive_shelf import COAST, DAYS, LEVELS, SITES, ST
from shelf_forecast import DECAY, GRAVITY, LEAD, RHO
from shelf_scores import evaluate_panel, targets

KEEP = ("control", "weighted", "published", "published_recent", "published_weighted")


def bounds(y, a, b):
    valid = np.isfinite(y) & np.isfinite(a) & np.isfinite(b)
    valid &= (valid.sum(1) >= 0.9 * y.shape[1])[:, None]
    if (valid.sum(1) > 0).sum() < 4:
        return {"unsupported": True}
    # For any common perturbation e, the additional advantage in squared
    # loss is linear in e because both forecasts share the same target.
    d = np.where(valid, (b - y) ** 2 - (a - y) ** 2, 0.0)
    weight = np.where(valid, 2 * (a - b), 0.0)
    signal = d.sum()

    def threshold(x):
        length = abs(x).sum()
        return float(abs(signal) / length) if length > 0 else None

    i, j = np.unravel_index(np.argmax(abs(d)), d.shape)
    s = signal - d[i, j]
    return {
        "pairs": int(valid.sum()),
        "candidate_m": float(np.sqrt(np.mean((y - a)[valid] ** 2))),
        "reference_m": float(np.sqrt(np.mean((y - b)[valid] ** 2))),
        "advantage_m2": float(signal),
        "arbitrary_bound_m": threshold(weight),
        "launch_bound_m": threshold(weight.sum(1)),
        "single_offset_m": threshold(weight.sum()),
        "largest_impact": {
            "day": DAYS[i],
            "hour": int(j + 1),
            "impact_m2": float(d[i, j]),
            "sign_change_without_point": bool(signal * s <= 0),
        },
    }


def margins(y, files):
    out = {}
    for j, s in enumerate(SITES):
        scores = {}
        for k in KEEP:
            if k != "weighted":
                scores[k] = bounds(
                    y[:, :, j], files["weighted"][:, :, j], files[k][:, :, j]
                )
        out[s] = scores
    return out


def main():
    src = dict(np.load(ST / "inputs.npz"))
    target = targets(src)
    out = {}
    for gap in (1, 2, 5):
        with np.load(ST / f"forecast-{gap}.npz") as f:
            original = {k: f[k] for k in KEEP}
        effect = 50 * DECAY * (1 - np.exp(-LEAD / 24)) / (RHO * GRAVITY)
        # A common barometer offset changes both the observed initial pressure
        # and recent mean. Its effect on the forecast starts near zero.
        changed = {
            **original,
            "high": original["weighted"] + effect[None, :, None],
            "low": original["weighted"] - effect[None, :, None],
        }
        out[str(gap)] = {
            "peak_m": float(effect.max()),
            "margins": margins(target, original),
        }
        for tag, stations in (("bay", LEVELS), ("coast", COAST)):
            out[str(gap)][tag] = evaluate_panel(target, changed, stations, daily=False)
    dump("metrology", out)


def test_sign_bound():
    y = np.zeros((4, 10))
    a = y.copy()
    b = y + 0.04
    report = bounds(y, a, b)
    np.testing.assert_allclose(report["arbitrary_bound_m"], 0.02)
    np.testing.assert_allclose(report["single_offset_m"], 0.02)
    b[:, 5:] *= -1
    trial = bounds(y, a, b)
    np.testing.assert_allclose(trial["arbitrary_bound_m"], 0.02)
    assert trial["single_offset_m"] is None or trial["single_offset_m"] > 1e9


if __name__ == "__main__":
    main()
