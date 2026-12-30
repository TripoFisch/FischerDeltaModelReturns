"""Run a registered salt diagnostic without access to later observations."""

import json
import sys
from pathlib import Path

import numpy as np
import parcel_memory as memory
from freeze_shape import OLD, PRIOR, admit, content, controls, digest, read
from front import CASES, PIN
from partition import fading
from phase_trust import apply

PHASE = Path(__file__).resolve().parent.parent / "salt_phase_trust_20261230"


def freeze(reference, dest, study):
    index = controls()[0]
    path = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(path) == PIN
    inputs = json.loads(path.read_bytes())["receipts"]
    locks = json.loads((PHASE / "receipts.json").read_bytes())
    files = {
        case: (
            OLD / "form" / (case + "-train.npz"),
            reference / (case + ".npz"),
            dest / (case + ".npz"),
        )
        for case in CASES
    }
    manifest = dest / "receipts.json"
    admit([manifest, *[p for group in files.values() for p in group]])
    log = {}
    for case, (training, baseline, output) in files.items():
        a = index["cases"][case]
        train = read(training, inputs[case]["train"])
        ref = read(baseline, locks[case]["lock"])
        assert train["t"][-1] == a["issue"] and np.all(np.diff(train["t"]) == 900)
        np.testing.assert_array_equal(
            ref["t"], a["issue"] + 900 * np.arange(1, a["n"] + 1)
        )
        raw = ref["raw"]
        shift, valid = fading(train["y"], raw)
        corrections, _ = apply(train["y"], raw, shift, valid)
        decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
        base = corrections["continuous"]
        uncut = raw + decay * base
        np.testing.assert_array_equal(np.maximum(0.0, uncut), ref["continuous"])
        out = {key: ref[key] for key in ("t", "station", "hold", "raw", "continuous")}
        curves, info = study.predict(train["y"], raw, shift, valid, base, decay)
        assert tuple(curves) == study.NAMES and not set(curves).intersection(out)
        clip = {"continuous": int(np.count_nonzero(uncut < 0))}
        for name, arr in curves.items():
            assert arr.shape == raw.shape and np.isfinite(arr).all()
            clip[name] = int(np.count_nonzero(arr < 0))
            out[name] = np.maximum(0.0, arr)
        np.savez(output, **out)
        log[case] = {
            "issue": a["issue"],
            "prior": locks[case]["lock"],
            "lock": content(out),
            "clipped": clip,
            "details": info,
        }
    manifest.write_text(json.dumps(log, indent=1, allow_nan=False) + "\n")
    print("locked", len(log))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]), memory)
