"""Discard the assumption that every part of a tide needs the same salt adjustment."""

import json
import sys
from pathlib import Path

import numpy as np

from freeze_shape import (
    OLD,
    CACHE,
    PRIOR,
    DATES,
    admit,
    content,
    controls,
    digest,
    read,
)
from partition import fading

NAMES = ("raw", "uniform", "amount", "slope", "rank")
CASES = DATES[-6:]
PIN = "ee7b886822626b83a962d3483acc7dac68c96850c90c78b7db8fd950607f178b"


def ranked(x, y, z):
    """Assign mid-ranks even on plateaus. Zero net departure within the block."""
    s = np.sort(z)
    q = (np.searchsorted(s, z, "left") + np.searchsorted(s, z, "right")) / (2 * len(s))
    a = (np.arange(len(x)) + 0.5) / len(x)
    v = np.interp(q, a, np.sort(y) - np.sort(x))
    return v - v.mean()


def changes(history, raw):
    shift, valid = fading(history, raw)
    base = np.broadcast_to(shift, raw.shape)
    fields = {name: base.copy() for name in NAMES[2:]}
    for j in np.flatnonzero(valid):
        y = history[-100:, j]
        ok = np.isfinite(y) & (y >= 0.0)
        x = raw[:100, j][ok]
        for i in range(0, len(raw), 100):
            section = slice(i, i + 100)
            block = raw[section, j]
            slope = abs(np.gradient(block)) if len(block) > 1 else np.zeros(1)
            for name, w in (("amount", block), ("slope", slope)):
                if w.mean() > 0:
                    fields[name][section, j] *= 0.5 + 0.5 * w / w.mean()
            fields["rank"][section, j] += 0.5 * ranked(x, y[ok], block)
    drift = 0.0
    for correction in fields.values():
        for i in range(0, len(raw), 100):
            drift = max(
                drift, float(abs(correction[i : i + 100].mean(axis=0) - shift).max())
            )
    assert drift < 1.0e-7
    return {"uniform": base, **fields}, drift


def curves(history, raw):
    assert np.isfinite(raw).all() and raw.min() >= 0
    increments, drift = changes(history, raw)
    decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
    out = {"raw": raw}
    counts = {}
    for name, change in increments.items():
        v = raw + change * decay
        counts[name] = int((v < 0).sum())
        out[name] = np.maximum(v, 0.0)
    return out, counts, drift


def freeze(dest):
    index, _, prior = controls()
    receipt = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(receipt) == PIN
    inputs = json.loads(receipt.read_bytes())["receipts"]
    jobs = {}
    allowed = [dest / "receipts.json"]
    for case in CASES:
        p = OLD / "form" / (case + "-train.npz")
        q = OLD / "form" / (case + "-field.npz")
        k = CACHE / "trace" / (case + "-actual.npz")
        h = OLD / "trace" / (case + "-conditional.npz")
        target = dest / (case + ".npz")
        jobs[case] = (p, q, k, h, target)
        allowed.extend(jobs[case])
    admit(allowed)
    report = {}
    for case, (p, q, k, h, target) in jobs.items():
        a = index["cases"][case]
        train = read(p, inputs[case]["train"])
        field = read(q, inputs[case]["field"])
        stations = read(k, prior[case + "-actual"]["hash"])
        reference = read(h, a["hydraulic"])
        assert train["t"][-1] == a["issue"] and set(field) == {"base"}
        np.testing.assert_array_equal(
            stations["t"], a["issue"] + 900 * np.arange(1, a["n"] + 1)
        )
        np.testing.assert_array_equal(stations["t"], reference["t"])
        outputs, counts, drift = curves(train["y"], field["base"])
        np.testing.assert_allclose(
            outputs["uniform"], reference["hydro"], atol=1.0e-7, rtol=1.0e-12
        )
        outputs.update(t=stations["t"], station=stations["mean"], hold=stations["hold"])
        np.savez(target, **outputs)
        report[case] = dict(
            issue=a["issue"],
            source=inputs[case]["field"],
            inputs=inputs[case]["train"],
            clipped=counts,
            max_drift=drift,
            lock=content(outputs),
        )
        print(case, counts, drift)
    (dest / "receipts.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]))
