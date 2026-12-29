"""Lekhaven moving-interface memory at fixed, instantaneous sensor elevations.

Only the sampling operator changes. The normalized swept area is a proxy,
since a moving layer boundary need not be a material interface. Keep the
archived transport and its layer means. This is a historical sensitivity.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

from rotterdam_transfer import DEPTHS, LABELS, PERIODS, SOURCE, area, peak_score, stats

HERE = Path(__file__).resolve().parent


def zones(levels, section):
    """Normalized wet area measured downwards, with uniform tidal dilation removed."""
    a = -area(levels, section)
    assert np.all(np.diff(a, axis=1) > 0)
    size = a[:, -1:] - a[:, :1]
    coords = -area(np.asarray(DEPTHS), section)
    gauges = np.clip((coords - a[:, :1]) / size, 0.0, 1.0)
    return (a - a[:, :1]) / size, gauges


def swept_offsets(old, new, prior, layer, mean, faces):
    """Preserve the receiving layer's integral and the local concentration bounds.

    Each old strip intersecting the current layer receives a constant anomaly.
    The preceding receiving-layer mean supplies the zero reference. The same
    anomaly is subtracted everywhere to keep the current total salt unchanged.
    A single limiter based on both P1 faces bounds every point in the layer.
    """
    lo, hi = new[layer : layer + 2]
    part = np.maximum(0.0, np.minimum(hi, old[1:]) - np.maximum(lo, old[:-1]))
    present = part > 0.0
    if part[layer] <= 0.0 or present.sum() < 2:
        return np.zeros_like(prior), 0.0
    anomaly = prior - prior[layer]
    anomaly -= (part @ anomaly) / part.sum()
    anomaly[~present] = 0.0
    lower = min(float(prior[present].min()), mean, min(faces))
    upper = max(float(prior[present].max()), mean, max(faces))
    scale = 1.0
    if anomaly.max() > 0.0:
        scale = min(scale, (upper - max(faces)) / anomaly.max())
    if anomaly.min() < 0.0:
        scale = min(scale, (min(faces) - lower) / -anomaly.min())
    assert 0 <= scale <= 1
    anomaly *= scale
    assert min(faces) + min(anomaly) >= lower - 1e-8
    assert max(faces) + max(anomaly) <= upper + 1e-8
    residual = abs(float(part @ anomaly)) / max(1.0, mean * (hi - lo))
    assert residual < 1e-10
    return anomaly, residual


def memory(levels, means, section, control):
    """Use the last complete model interval once. Never carry previous predictions."""
    from fdmr_plugins.layered import sample_p1_profile

    valid = (np.diff(levels, axis=1) < -0.001).all(axis=1)
    indices = np.flatnonzero(valid[1:] & valid[:-1]) + 1
    edges, gauges = zones(levels[indices], section)
    before, _ = zones(levels[indices - 1], section)
    result = control.copy()
    largest = 0.0
    changed = 0
    for i, new, old, q in zip(indices, edges, before, gauges, strict=True):
        z = levels[i]
        current = np.searchsorted(new[1:-1], q, side="left")
        former = np.searchsorted(old[1:-1], q, side="left")
        for j in range(3):
            # At z[j], the layer just above has priority. Approach from inside.
            faces = [
                sample_p1_profile(
                    z, means[i], h, section_z=section[0], section_w=section[1]
                )
                for h in (np.nextafter(z[j], z[j + 1]), z[j + 1])
            ]
            shifts, residual = swept_offsets(
                old, new, means[i - 1], j, means[i, j], faces
            )
            largest = max(largest, residual)
            changed += int(np.any(abs(shifts) > 1e-8))
            use = current == j
            result[i, use] += shifts[former[use]]
    return result, {
        "eligible_columns": len(indices),
        "layers_with_memory": changed,
        "max_relative_inventory_error": largest,
    }


def compare(method, operator):
    """Apply the original six-period guards separately to a single operator."""
    receipts, records, pooled, tides, reasons = {}, {}, [], [], []
    for period in PERIODS:
        inputs = []
        for prefix in ("nl_current_", "profile_"):
            path = SOURCE / (prefix + period + ".json")
            raw = path.read_bytes()
            receipts[path.name] = hashlib.sha256(raw).hexdigest()
            inputs.append(json.loads(raw))
        ref, column = inputs
        assert column["first"] == ref["start"]
        rows = np.asarray(column["rows"], float)
        assert rows.shape == (1152, 7)
        control = np.column_stack(
            [ref["trace"][k]["model"] for k in LABELS[:3]]
        ).astype(float)
        trial, audit = operator(
            rows[:, :4], rows[:, 4:] * 554.0, column["section"], control
        )
        assert (
            trial.shape == control.shape
            and np.isfinite(trial).all()
            and trial.min() >= -1e-8
        )
        obs = np.column_stack([ref["trace"][k]["observed"] for k in LABELS[:3]]).astype(
            float
        )
        values = np.stack([obs, control, trial], axis=2)
        values = np.concatenate([values, values[:, 2:3] - values[:, :1]], axis=1)
        pooled.append(values)
        fields = {k: stats(values[:, j]) for j, k in enumerate(LABELS)}
        losses = {}
        for k, scores in fields.items():
            saved = ref["scores"][k]
            old, new = scores["rmse"]
            assert scores["n"] == saved["n"]
            np.testing.assert_allclose(old, saved["rmse"], rtol=1e-7, atol=1e-6)
            if new > old:
                losses[k] = new - old
            if new > 1.05 * old:
                reasons.append(f"{period} {k} RMSE loss above 5%")
        peaks = []
        for a, b, i, j, top, old in ref["tides"]:
            h = a + int(np.argmax(trial[a:b, 2]))
            np.testing.assert_allclose(
                [obs[i, 2], control[j, 2]], [top, old], rtol=1e-7, atol=1e-6
            )
            peaks.append([a, b, top, old, float(trial[h, 2]), i, j, h])
        tides.extend(peaks)
        records[period] = {
            "start": ref["start"],
            "end": ref["end"],
            "audit": audit,
            "changed_samples": (abs(trial - control) > 1e-8).sum(axis=0).tolist(),
            "depths": fields,
            "rmse_losses_mg_l": losses,
            "deep_tides": peak_score(peaks),
            "peaks": peaks,
        }
    joined = np.concatenate(pooled)
    metrics = {k: stats(joined[:, j], single=False) for j, k in enumerate(LABELS)}
    deep = peak_score(tides)
    if metrics["lower"]["rmse"][1] >= metrics["lower"]["rmse"][0]:
        reasons.append("deep RMSE did not improve")
    if deep["peak_mae_mg_l"][1] >= deep["peak_mae_mg_l"][0]:
        reasons.append("deep peak MAE did not improve")
    if deep["peak_timing_mae_minutes"][1] > deep["peak_timing_mae_minutes"][0]:
        reasons.append("deep peak timing worsened")
    if abs(deep["peak_bias_mg_l"][1]) > abs(deep["peak_bias_mg_l"][0]):
        reasons.append("absolute deep peak bias increased")
    result = {
        "order": ["original", method],
        "m2_amplitude_order": ["observed", "original", method],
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
        "pooled": metrics,
        "deep_tides": deep,
        "reasons": reasons,
        "eligible": not reasons,
    }
    path = HERE / f"rotterdam-{method}.json"
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(method, metrics["lower"], deep, reasons)


if __name__ == "__main__":
    compare("flux", memory)
