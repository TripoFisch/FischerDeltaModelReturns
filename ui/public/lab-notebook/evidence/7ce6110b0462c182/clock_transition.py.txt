"""Compare launch continuity with agreement between two estimates."""

import json
import sys
from pathlib import Path

import numpy as np
from delivery_phase import available
from freeze_shape import OLD, PRIOR, admit, content, controls, digest, read
from front import CASES, PIN
from latency_clock import MODES, ROOT, combine
from numpy.lib.stride_tricks import sliding_window_view
from partition import fading
from phase_trust import apply
from pulse_clock import CYCLE, adjust, earlier, infer

NAMES = ("taper", "stationary", "moving", "half")


def ramp(n):
    """Advance smoothly across the first double M2 period."""
    ratio = np.minimum(1.0, np.arange(1, n + 1) / CYCLE)
    return 0.5 * (1.0 - np.cos(np.pi * ratio))


def fractions(x, station, diff):
    """Minimize centered squared disagreement in each 25-hour window."""
    gap = sliding_window_view(station - x, 100)
    move = sliding_window_view(diff, 100)
    safe = np.isfinite(gap).all(axis=1)
    fraction = np.zeros(len(safe))
    gap = gap[safe]
    move = move[safe]
    gap = gap - gap.mean(axis=1, keepdims=True)
    move = move - move.mean(axis=1, keepdims=True)
    energy = np.einsum("ij,ij->i", move, move)
    proj = np.einsum("ij,ij->i", move, gap)
    fraction[safe] = np.clip(
        np.divide(proj, energy, out=np.zeros_like(proj), where=energy > 1.0e-12),
        0.0,
        1.0,
    )
    return fraction[np.clip(np.arange(len(x)) - 49, 0, len(safe) - 1)]


def update(train, x, station):
    shift, ok = fading(train, x)
    fade = np.exp(-np.arange(1, len(x) + 1)[:, None] / 480.0)
    base = x + fade * apply(train, x, shift, ok)[0]["continuous"]
    out = {k: base.copy() for k in ("midpoint", *NAMES)}
    alpha = ramp(len(x))
    for j in np.flatnonzero(ok):
        p = x[:, j]
        lag = infer(earlier(train[:, j]), p)
        d = (
            combine({k: adjust(p, a) for k, a in lag.items()}, lag)["midpoint"]
            * fade[:, 0]
        )
        if not np.any(d):
            continue
        w = fractions(base[:, j], station[:, j], d)
        for k, c in zip(out, (1.0, alpha, w[0], w, 0.5), strict=True):
            out[k][:, j] += c * d
    out["continuous"] = base
    return {k: np.maximum(v, 0.0) for k, v in out.items()}


def jump(fc, last):
    valid = np.isfinite(last) & (last >= 0) & np.isfinite(fc["station"][0])
    return {
        key: abs(
            0.5 * (fc[key][0, valid] + fc["station"][0, valid]) - last[valid]
        ).tolist()
        for key in ("continuous", "midpoint", *NAMES)
    }


def freeze(source, dest):
    idx = controls()[0]
    spec = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(spec) == PIN
    digests = json.loads(spec.read_bytes())["receipts"]
    locks = json.loads(
        (ROOT / "salt_pulse_latency_20261230/receipts.json").read_bytes()
    )
    history = json.loads(
        (ROOT / "salt_phase_delivery_20261230/receipts.json").read_bytes()
    )
    manifest = dest / "receipts.json"
    permitted = [manifest]
    for c in CASES:
        permitted.extend(
            [OLD / "form" / (c + "-train.npz"), OLD / "form" / (c + "-field.npz")]
        )
        for m in MODES:
            name = m + "-" + c + ".npz"
            permitted.extend([source / name, dest / name])
    admit(permitted)
    records = {}
    for c in CASES:
        a = idx["cases"][c]
        train = read(OLD / "form" / (c + "-train.npz"), digests[c]["train"])
        x = read(OLD / "form" / (c + "-field.npz"), digests[c]["field"])["base"]
        assert a["issue"] == train["t"][-1] and np.all(np.diff(train["t"]) == 900)
        for m, lag in MODES.items():
            key = m + "-" + c
            ref = locks[key]
            assert (
                a["issue"] == ref["issue"] and ref["cutoff"] == a["issue"] - 900 * lag
            )
            control = read(source / (key + ".npz"), ref["lock"])
            np.testing.assert_array_equal(
                control["t"], a["issue"] + 900 * np.arange(1, a["n"] + 1)
            )
            y = available(train["y"], m)
            assert content({"masked": y}) == history[key]["history"]
            assert not np.isfinite(y[train["t"] > ref["cutoff"]]).any()
            fc = update(y, x, control["station"])
            for k in ("continuous", "midpoint"):
                np.testing.assert_array_equal(fc[k], control[k])
            fc.update({k: control[k] for k in ("hold", "station", "t")})
            records[key] = {
                "prior": ref["lock"],
                "lock": content(fc),
                "steps": jump(fc, y[-1]) if m == "now" else {},
            }
            np.savez(dest / (key + ".npz"), **fc)
    manifest.write_text(json.dumps(records, indent=1, allow_nan=False) + "\n")
    print("locked", len(records))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))
