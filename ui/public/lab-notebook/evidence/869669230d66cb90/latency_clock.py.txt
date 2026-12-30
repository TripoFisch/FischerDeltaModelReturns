"""Reconstruct each as-of pulse forecast before reading any paired scores."""

import json
import sys
from pathlib import Path

import numpy as np
from delivery_phase import available
from freeze_shape import OLD, PRIOR, admit, content, controls, digest, read
from front import CASES, PIN
from partition import fading
from phase_trust import apply
from pulse_clock import adjust, earlier, infer

ROOT = Path(__file__).resolve().parent.parent
MODES = {"now": 0, "hour": 4, "six": 24, "spike": 0}
NAMES = ("wave", "limb", "crossing", "agreement", "midpoint", "confidence")


def combine(diffs, s):
    a, b = s["wave"], s["limb"]
    agree = a * b > 0
    common = (
        diffs["wave" if abs(a) < abs(b) else "limb"]
        if agree
        else np.zeros_like(diffs["wave"])
    )
    return {
        **diffs,
        "agreement": common,
        "midpoint": 0.5 * (diffs["wave"] + diffs["limb"]),
        "confidence": common * max(0.0, 1.0 - abs(a - b) / 8.0),
    }


def clocks(history, raw):
    shift, valid = fading(history, raw)
    decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
    baseline = raw + decay * apply(history, raw, shift, valid)[0]["continuous"]
    out = {k: baseline.copy() for k in NAMES}
    details = []
    for j in np.flatnonzero(valid):
        shifts = infer(earlier(history[:, j]), raw[:, j])
        details.append({"index": int(j), **shifts})
        diffs = combine({k: adjust(raw[:, j], v) for k, v in shifts.items()}, shifts)
        for k, z in diffs.items():
            out[k][:, j] += z * decay[:, 0]
    out["continuous"] = baseline
    return {k: np.maximum(0.0, v) for k, v in out.items()}, details


def generate(base, dest):
    index = controls()[0]
    p = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(p) == PIN
    inp = json.loads(p.read_bytes())["receipts"]
    prior = json.loads(
        (ROOT / "salt_phase_delivery_20261230/receipts.json").read_bytes()
    )
    normal = json.loads((ROOT / "salt_pulse_clock_20261230/receipts.json").read_bytes())
    log = dest / "receipts.json"
    files = [log]
    for c in CASES:
        files.extend(
            [
                OLD / "form" / (c + "-train.npz"),
                OLD / "form" / (c + "-field.npz"),
                base / "pulse" / (c + ".npz"),
            ]
        )
        for m in MODES:
            name = m + "-" + c + ".npz"
            files.extend([base / "stress" / name, dest / name])
    admit(files)
    manifest = {}
    for c in CASES:
        train = read(OLD / "form" / (c + "-train.npz"), inp[c]["train"])
        raw = read(OLD / "form" / (c + "-field.npz"), inp[c]["field"])["base"]
        issue = index["cases"][c]["issue"]
        assert train["t"][-1] == issue and np.all(np.diff(train["t"]) == 900)
        for m, d in MODES.items():
            key = m + "-" + c
            rec = prior[key]
            assert rec["issue"] == issue and rec["cutoff"] == issue - d * 900
            h = available(train["y"], m)
            assert content({"masked": h}) == rec["history"]
            assert not np.isfinite(h[train["t"] > rec["cutoff"]]).any()
            ref = read(base / "stress" / (key + ".npz"), rec["lock"])
            np.testing.assert_array_equal(
                ref["t"], issue + 900 * np.arange(1, len(raw) + 1)
            )
            out, details = clocks(h, raw)
            np.testing.assert_array_equal(out["continuous"], ref["continuous"])
            out.update({k: ref[k] for k in ("hold", "station", "t")})
            if m == "now":
                old = read(base / "pulse" / (c + ".npz"), normal[c]["lock"])
                for k in old:
                    np.testing.assert_array_equal(raw if k == "raw" else out[k], old[k])
            np.savez(dest / (key + ".npz"), **out)
            manifest[key] = {
                "lock": content(out),
                "prior": rec["lock"],
                "issue": issue,
                "cutoff": rec["cutoff"],
                "shifts": details,
            }
    log.write_text(json.dumps(manifest, indent=1, allow_nan=False) + "\n")
    print("locked", len(manifest))


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
