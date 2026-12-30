"""Freeze predictions under the prior four availability scenarios."""

import json
import sys
from pathlib import Path

import numpy as np
import pulse_veto
from delivery_phase import available
from freeze_shape import OLD, PRIOR, admit, content, controls, digest, read
from front import CASES, PIN
from latency_clock import MODES, ROOT, combine
from partition import fading
from phase_trust import apply
from pulse_clock import adjust, earlier, infer


def run(history, raw, study):
    shift, valid = fading(history, raw)
    decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
    base = raw + decay * apply(history, raw, shift, valid)[0]["continuous"]
    out = {k: base.copy() for k in ("midpoint", *study.NAMES)}
    log = []
    for j in np.flatnonzero(valid):
        x = raw[:, j]
        y = history[:, j]
        choices = infer(earlier(y), x)
        delta = (
            combine({k: adjust(x, v) for k, v in choices.items()}, choices)["midpoint"]
            * decay[:, 0]
        )
        out["midpoint"][:, j] += delta
        if not np.any(delta):
            continue
        w = study.weights(y, x, base[:, j], delta, choices)
        assert set(w) == set(study.NAMES)
        log.append({"index": int(j), **w})
        for key, weight in w.items():
            assert 0 <= weight <= 1
            out[key][:, j] += delta * weight
    out["continuous"] = base
    return {k: np.maximum(v, 0.0) for k, v in out.items()}, log


def freeze(source, dest, study=pulse_veto):
    idx = controls()[0]
    lock = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(lock) == PIN
    inputs = json.loads(lock.read_bytes())["receipts"]
    receipt = json.loads(
        (ROOT / "salt_pulse_latency_20261230/receipts.json").read_bytes()
    )
    past = json.loads(
        (ROOT / "salt_phase_delivery_20261230/receipts.json").read_bytes()
    )
    manifest = dest / "receipts.json"
    files = [manifest]
    for c in CASES:
        files.extend(
            [OLD / "form" / (c + "-train.npz"), OLD / "form" / (c + "-field.npz")]
        )
        for m in MODES:
            name = m + "-" + c + ".npz"
            files.extend([source / name, dest / name])
    admit(files)
    results = {}
    for c in CASES:
        a = idx["cases"][c]
        train = read(OLD / "form" / (c + "-train.npz"), inputs[c]["train"])
        raw = read(OLD / "form" / (c + "-field.npz"), inputs[c]["field"])["base"]
        assert train["t"][-1] == a["issue"] and np.all(np.diff(train["t"]) == 900)
        for m, lag in MODES.items():
            key = m + "-" + c
            r = receipt[key]
            original = read(source / (key + ".npz"), r["lock"])
            assert r["issue"] == a["issue"] and r["cutoff"] == a["issue"] - lag * 900
            np.testing.assert_array_equal(
                original["t"], a["issue"] + 900 * np.arange(1, a["n"] + 1)
            )
            h = available(train["y"], m)
            assert content({"masked": h}) == past[key]["history"]
            assert not np.isfinite(h[train["t"] > r["cutoff"]]).any()
            values, details = run(h, raw, study)
            for name in ("continuous", "midpoint"):
                np.testing.assert_array_equal(values[name], original[name])
            values.update({k: original[k] for k in ("t", "station", "hold")})
            results[key] = {
                "prior": r["lock"],
                "lock": content(values),
                "weights": details,
            }
            np.savez(dest / (key + ".npz"), **values)
    manifest.write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")
    print("locked", len(results))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))
