"""Predict from only the original six fields, masked inputs and pinned station estimates."""

from pathlib import Path
import json
import sys

import numpy as np

from delivery_phase import available, variants
from freeze_shape import OLD, PRIOR, controls, digest, admit, content, read
from front import PIN, CASES
from prepare_transfer import diagnostics

MODES = {"now": 0, "hour": 4, "six": 24, "spike": 0}
KEYS = ("uniform", "coherent", "continuous", "minimum", "coverage")
ROOT = Path(__file__).resolve().parent.parent


def generate(base, folder):
    index = controls()[0]
    book = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(book) == PIN
    sources = json.loads(book.read_bytes())["receipts"]
    named = {
        m: json.loads((ROOT / "salt_delivery_20261230" / (m + ".json")).read_bytes())
        for m in MODES
    }
    original = json.loads(
        (ROOT / "salt_phase_trust_20261230" / "receipts.json").read_bytes()
    )
    allowed = [folder / "receipts.json"]
    for case in CASES:
        allowed.extend(
            [
                OLD / "form" / (case + "-train.npz"),
                OLD / "form" / (case + "-field.npz"),
                base / "phase" / (case + ".npz"),
            ]
        )
        for mode in MODES:
            allowed.extend(
                [
                    base / "delivery" / (mode + "-" + case + "-actual.npz"),
                    folder / (mode + "-" + case + ".npz"),
                ]
            )
    admit(allowed)
    manifest = {}
    for case in CASES:
        issue = index["cases"][case]["issue"]
        source = sources[case]
        train = read(OLD / "form" / (case + "-train.npz"), source["train"])
        field = read(OLD / "form" / (case + "-field.npz"), source["field"])
        assert train["t"][-1] == issue and np.all(np.diff(train["t"]) == 900)
        assert set(field) == {"base"} and field["base"].shape == (source["n"], 43)
        for mode, age in MODES.items():
            key = mode + "-" + case
            receipt = named[mode][case + "-actual"]
            view = read(base / "delivery" / (key + "-actual.npz"), receipt["forecast"])
            assert receipt["cutoff"] == issue - age * 900
            np.testing.assert_array_equal(
                view["t"], issue + 900 * np.arange(1, source["n"] + 1)
            )
            y = available(train["y"], mode)
            assert not np.isfinite(y[train["t"] > receipt["cutoff"]]).any()
            curves = variants(y, field["base"])
            assert tuple(curves) == KEYS and all(
                np.isfinite(a).all() for a in curves.values()
            )
            variation = {k: diagnostics(x) for k, x in curves.items()}
            curves.update(t=view["t"], hold=view["hold"], station=view["mean"])
            if mode == "now":
                previous = read(
                    base / "phase" / (case + ".npz"), original[case]["lock"]
                )
                for k in ("t", "hold", "station", "uniform", "coherent", "continuous"):
                    np.testing.assert_array_equal(curves[k], previous[k])
            valid = np.isfinite(y[-300:]) & (y[-300:] >= 0)
            counts = valid.reshape(3, 100, 43).sum(1)
            level = counts[-1] >= 75
            shape = level & ((counts >= 75).sum(0) >= 2)
            station = np.isfinite(curves["station"][0])
            manifest[key] = dict(
                issue=issue,
                cutoff=receipt["cutoff"],
                history=content({"masked": y}),
                lock=content(curves),
                source=source["field"],
                station=receipt["forecast"],
                eligible=int(station.sum()),
                level=int((station & level).sum()),
                shape=int((station & shape).sum()),
                continuity=variation,
            )
            np.savez(folder / (key + ".npz"), **curves)
    (folder / "receipts.json").write_text(
        json.dumps(manifest, indent=1, allow_nan=False) + "\n"
    )
    print("Frozen", len(manifest))


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
