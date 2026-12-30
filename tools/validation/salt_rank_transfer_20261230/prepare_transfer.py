"""Prepare each family in a process denied access to scores and observations after issue."""

from pathlib import Path
import json
import sys

import numpy as np

from freeze_shape import OLD, PRIOR, CACHE, controls, digest, read, admit, content
from front import PIN, CASES, curves
from partition import fading


def model(kind):
    if kind == "rank":
        import repeat_rank as method
    elif kind == "phase":
        import phase_trust as method
    elif kind == "level":
        import level_shift as method
    else:
        raise ValueError(kind)
    return method


def diagnostics(x):
    d = abs(np.diff(x, axis=0))
    return dict(
        variation=float(d.mean()),
        seams=float(d[99::100].mean()),
        maximum=float(d.max()),
    )


def prepare(kind, dest):
    method = model(kind)
    index, _, prior = controls()
    receipt = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(receipt) == PIN
    inputs = json.loads(receipt.read_bytes())["receipts"]
    controls_digest = json.loads(
        (
            Path(__file__).resolve().parent.parent
            / "salt_front_replay_20261230"
            / "receipts.json"
        ).read_bytes()
    )
    paths = {}
    for case in CASES:
        paths[case] = (
            OLD / "form" / (case + "-train.npz"),
            OLD / "form" / (case + "-field.npz"),
            CACHE / "trace" / (case + "-actual.npz"),
            dest / (case + ".npz"),
        )
    manifest = dest / "receipts.json"
    admit([manifest, *[path for job in paths.values() for path in job]])
    report = {}
    for case, (p, q, k, target) in paths.items():
        a = index["cases"][case]
        train = read(p, inputs[case]["train"])
        raw = read(q, inputs[case]["field"])["base"]
        view = read(k, prior[case + "-actual"]["hash"])
        assert train["t"][-1] == a["issue"] and np.all(np.diff(train["t"]) == 900)
        np.testing.assert_array_equal(
            view["t"], a["issue"] + 900 * np.arange(1, a["n"] + 1)
        )
        fixed, _, _ = curves(train["y"], raw)
        fixed.update(t=view["t"], station=view["mean"], hold=view["hold"])
        assert content(fixed) == controls_digest[case]["lock"]
        out = {
            name: fixed[name]
            for name in ("t", "raw", "station", "hold", "uniform", "rank")
        }
        offset, enabled = fading(train["y"], raw)
        corrections, details = method.apply(train["y"], raw, offset, enabled)
        decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
        counts = {}
        for key, change in corrections.items():
            y = raw + change * decay
            assert np.isfinite(y).all()
            counts[key] = int((y < 0).sum())
            out[key] = np.maximum(0.0, y)
        assert set(corrections) == set(method.NAMES)
        variation = {k: diagnostics(out[k]) for k in ("uniform", "rank", *method.NAMES)}
        np.savez(target, **out)
        report[case] = dict(
            issue=a["issue"],
            original=controls_digest[case]["lock"],
            diagnostics=details,
            clipped=counts,
            variation=variation,
            lock=content(out),
        )
    manifest.write_text(json.dumps(report, indent=1, allow_nan=False) + "\n")
    print(kind, "locked", len(report))


if __name__ == "__main__":
    prepare(sys.argv[1], Path(sys.argv[2]))
