"""Test a conservative sensor reconstruction on archived Lekhaven chloride.

Only the observation operator changes. Reuse the published fill-200 salt and
water trajectories, depth masks and tidal windows from the eighteenth review.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "scorecard_20261225/eighteenth/evidence"
PERIODS = ("aug25", "jan25", "pia", "oct", "autumn", "feb22nl")
LABELS = ("upper", "middle", "lower", "gradient")
DEPTHS = (-2.5, -5.0, -7.0)
M2 = 12.4206


def mc_slopes(edges, means):
    """Bounded monotonized central slopes in cumulative volume or wet area.

    Each row is a section. Require strictly increasing faces. The end cells
    remain constant. The slope through each cell midpoint preserves its mean.
    """
    x = np.asarray(edges, float)
    y = np.asarray(means, float)
    if x.ndim != 2 or y.shape != (len(x), x.shape[1] - 1) or not y.shape[1]:
        raise ValueError("expected one more boundary than mean per section")
    widths = np.diff(x, axis=1)
    if np.any(widths <= 0) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("invalid cell widths or means")
    c = (x[:, 1:] + x[:, :-1]) / 2
    slopes = np.zeros_like(y)
    delta = np.diff(y, axis=1)
    d = delta / np.diff(c, axis=1)
    centered = (y[:, 2:] - y[:, :-2]) / (c[:, 2:] - c[:, :-2])
    cap = 2 * np.minimum(abs(delta[:, :-1]), abs(delta[:, 1:])) / widths[:, 1:-1]
    limit = np.minimum.reduce(
        [2 * abs(d[:, :-1]), abs(centered), 2 * abs(d[:, 1:]), cap]
    )
    slopes[:, 1:-1] = np.where(d[:, :-1] * d[:, 1:] > 0, np.sign(centered) * limit, 0.0)
    excursion = slopes * widths / 2
    left, right = y - excursion, y + excursion
    np.testing.assert_allclose(
        (left + right) * widths / 2, y * widths, rtol=1e-12, atol=1e-9
    )
    for side in (left[:, 1:], right[:, :-1]):
        assert np.all(side >= np.minimum(y[:, :-1], y[:, 1:]) - 1e-9)
        assert np.all(side <= np.maximum(y[:, :-1], y[:, 1:]) + 1e-9)
    return slopes


def mc_sample(edges, means, locations):
    """Sample one or more area coordinates per row. Use first cell at a tie."""
    x = np.asarray(edges, float)
    y = np.asarray(means, float)
    slopes = mc_slopes(x, y)
    p = np.asarray(locations, float)
    if p.ndim != 2 or len(p) != len(x) or not np.isfinite(p).all():
        raise ValueError("supply one row of coordinates per section")
    p = np.clip(p, x[:, :1], x[:, -1:])
    idx = (p[:, :, None] > x[:, None, 1:-1]).sum(axis=2)
    i = np.arange(len(x))[:, None]
    mid = (x[i, idx] + x[i, idx + 1]) / 2
    return y[i, idx] + slopes[i, idx] * (p - mid)


def area(z, section):
    """Integrate the original piecewise linear width in metres from the bed."""
    h, width = np.asarray(section, float)
    knots = np.r_[0.0, np.cumsum((width[1:] + width[:-1]) * np.diff(h) / 2)]
    j = np.clip(np.searchsorted(h, z, side="right") - 1, 0, len(width) - 1)
    return knots[j] + (width[j] + np.interp(z, h, width)) * (z - h[j]) / 2


def harmonic(series, mask):
    """Joint trend plus M2, S2, K1 and O1 on the identical 10-minute mask."""
    if mask.mean() < 0.75:
        return None
    h = np.flatnonzero(mask) / 6
    cols = [np.ones_like(h), h - h.mean()]
    for period in (M2, 12.0, 23.9345, 25.8193):
        phase = h * (2 * np.pi / period)
        cols.extend((np.cos(phase), np.sin(phase)))
    coeff = np.linalg.lstsq(np.column_stack(cols), series[mask], rcond=None)[0]
    amp = np.hypot(*coeff[2:4])
    shifts = np.arctan2(coeff[3], coeff[2]) / (2 * np.pi)
    lag = ((shifts[1:] - shifts[0] + 0.5) % 1 - 0.5) * M2 * 60
    return {
        "amplitude_mg_l": amp.tolist(),
        "amplitude_abs_error_mg_l": abs(amp[1:] - amp[0]).tolist(),
        "timing_signed_minutes": lag.tolist(),
        "timing_abs_minutes": abs(lag).tolist(),
    }


def stats(series, single=True):
    good = np.isfinite(series[:, 0])
    assert good.any() and np.isfinite(series[:, 1:]).all()
    err = series[good, 1:] - series[good, :1]
    out = {
        "n": int(good.sum()),
        "bias": err.mean(axis=0).tolist(),
        "mae": np.abs(err).mean(axis=0).tolist(),
        "rmse": np.sqrt((err**2).mean(axis=0)).tolist(),
    }
    if single:
        out["m2"] = harmonic(series, good)
    return out


def peak_score(peaks):
    p = np.asarray(peaks, float)
    diff = p[:, 3:5] - p[:, 2:3]
    dt = (p[:, 6:8] - p[:, 5:6]) * 10
    return {
        "n": len(p),
        "peak_mae_mg_l": abs(diff).mean(axis=0).tolist(),
        "peak_bias_mg_l": diff.mean(axis=0).tolist(),
        "peak_timing_mae_minutes": abs(dt).mean(axis=0).tolist(),
        "peak_timing_bias_minutes": dt.mean(axis=0).tolist(),
    }


def period(name, receipts):
    def load(prefix):
        p = SOURCE / (prefix + name + ".json")
        raw = p.read_bytes()
        receipts[p.name] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw)

    ref, column = load("nl_current_"), load("profile_")
    assert column["first"] == ref["start"]
    rows = np.asarray(column["rows"], float)
    assert rows.shape == (1152, 7)
    levels, means = rows[:, :4], rows[:, 4:] * 554.0
    control, obs = [
        np.column_stack([ref["trace"][k][v] for k in LABELS[:3]]).astype(float)
        for v in ("model", "observed")
    ]
    trial = control.copy()
    wet = (np.diff(levels, axis=1) < -0.001).all(axis=1)
    edges = -area(levels[wet], column["section"])
    queries = -area(np.asarray(DEPTHS), column["section"])
    trial[wet] = mc_sample(
        edges, means[wet], np.broadcast_to(queries, means[wet].shape)
    )
    assert np.isfinite(trial).all() and trial.min() >= -1e-8
    values = np.stack([obs, control, trial], axis=2)
    values = np.concatenate([values, values[:, 2:3] - values[:, :1]], axis=1)
    fields = {k: stats(values[:, j]) for j, k in enumerate(LABELS)}
    for k, score in fields.items():
        saved = ref["scores"][k]
        assert score["n"] == saved["n"]
        np.testing.assert_allclose(
            score["rmse"][0], saved["rmse"], rtol=1e-7, atol=1e-6
        )
    peaks = []
    for a, b, i, j, top, old in ref["tides"]:
        h = a + int(np.argmax(trial[a:b, 2]))
        np.testing.assert_allclose(
            [obs[i, 2], control[j, 2]], [top, old], rtol=1e-7, atol=1e-6
        )
        peaks.append([a, b, top, old, float(trial[h, 2]), i, j, h])
    row = {
        "start": ref["start"],
        "end": ref["end"],
        "reconstructed_columns": int(wet.sum()),
        "changed_samples": (abs(trial - control) > 1e-8).sum(axis=0).tolist(),
        "depths": fields,
        "deep_tides": peak_score(peaks),
        "peaks": peaks,
    }
    return row, values, peaks


def main():
    records, receipts, blocks, peaks = {}, {}, [], []
    reasons = []
    for p in PERIODS:
        records[p], series, tides = period(p, receipts)
        blocks.append(series)
        peaks.extend(tides)
        for k, scores in records[p]["depths"].items():
            old, new = scores["rmse"]
            if new > 1.05 * old:
                reasons.append(f"{p} {k} RMSE loss above 5%")
    joined = np.concatenate(blocks)
    pooled = {k: stats(joined[:, j], single=False) for j, k in enumerate(LABELS)}
    deep = peak_score(peaks)
    if pooled["lower"]["rmse"][1] >= pooled["lower"]["rmse"][0]:
        reasons.append("deep RMSE did not improve")
    if deep["peak_mae_mg_l"][1] >= deep["peak_mae_mg_l"][0]:
        reasons.append("deep peak MAE did not improve")
    if deep["peak_timing_mae_minutes"][1] > deep["peak_timing_mae_minutes"][0]:
        reasons.append("deep peak timing worsened")
    if abs(deep["peak_bias_mg_l"][1]) > abs(deep["peak_bias_mg_l"][0]):
        reasons.append("absolute deep peak bias increased")
    result = {
        "order": ["original", "area_mc"],
        "m2_amplitude_order": ["observed", "original", "area_mc"],
        "peaks_order": [
            "begin",
            "end_exclusive",
            "obs",
            "old",
            "trial",
            "obs_idx",
            "old_idx",
            "trial_idx",
        ],
        "concentration_units": "mg/L chloride",
        "depths_m_NAP": DEPTHS,
        "gradient": "lower minus upper",
        "sha256": receipts,
        "periods": records,
        "pooled": pooled,
        "deep_tides": deep,
        "reasons": reasons,
        "eligible": not reasons,
    }
    HERE.joinpath("rotterdam-transfer.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print("Rotterdam", pooled["lower"], deep, reasons)


if __name__ == "__main__":
    main()
