"""Portable supplementary score checks, requiring only NumPy and Python 3.11."""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

NAMES = (
    "hold",
    "published",
    "published_recent",
    "annual15",
    "control",
    "weighted",
    "slow",
    "linear",
    "instant",
    "published_weighted",
    "regional",
    "common",
)
BANDS = {
    "whole": slice(0, 336),
    "short": slice(0, 48),
    "middle": slice(48, 168),
    "week2": slice(168, 336),
    "day14": slice(312, 336),
}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def archive():
    # Keep original agency bodies and input dumps out of the public study.
    # Signed residuals allow direct recomputation of all absolute-error scores.
    root = Path(os.environ["ST"])
    stamps = {}
    with np.load(root / "inputs.npz") as inputs:
        j = np.searchsorted(inputs["t"], inputs["origin"])[:, None] + np.arange(1, 337)
        for gap, case in ((1, "primary"), (5, "delay5"), (1, "finite")):
            y = inputs["raw" if case == "finite" else "obs"][j]
            for panel, sites in (("bay", slice(0, 7)), ("coast", slice(7, 10))):
                with np.load(root / f"forecast-{gap}.npz") as pred:
                    errors = {k: (pred[k] - y)[:, :, sites] for k in NAMES}
                file = Path(f"errors-{panel}-{case}.npz")
                np.savez_compressed(file, issue=inputs["origin"], **errors)
                stamps[file.name] = digest(file)
    Path("errors.json").write_text(json.dumps(stamps, indent=2) + "\n")


def verify():
    stamps = json.loads(Path("errors.json").read_bytes())
    count = 0
    for filename, expected in stamps.items():
        file = Path(filename)
        assert file.name == filename and digest(file) == expected
        scores = json.loads(
            Path(file.stem.removeprefix("errors-") + ".json").read_bytes()
        )
        with np.load(file, allow_pickle=False) as doc:
            arrivals = doc["issue"]
            assert len(arrivals) == 14 and np.all(np.diff(arrivals) == 21 * 86400)
            residuals = {k: doc[k] for k in NAMES}
        for shared, panel in ((True, "simultaneous"), (False, "principal")):
            for name, window in BANDS.items():
                entry = scores[panel]["bands"][name]
                part = {k: v[:, window] for k, v in residuals.items()}
                valid = np.stack([np.isfinite(v) for v in part.values()]).all(0)
                if shared:
                    valid &= valid.all(2)[:, :, None]
                valid &= (valid.sum(1) >= valid.shape[1] * 0.9)[:, None]
                np.testing.assert_array_equal(entry["complete"], valid.any(1).sum(0))
                selected = valid.any(1).sum(0) >= 4
                if not (selected.all() if shared else selected.any()):
                    assert "metrics" not in entry
                    continue
                for k, e in part.items():
                    sample = np.where(valid, e, np.nan)[:, :, selected]
                    rmse = np.sqrt(np.nanmean(sample * sample, (0, 1)))
                    mae = np.nanmean(abs(sample), (0, 1))
                    bias = np.nanmean(sample, (0, 1))
                    metric = entry["metrics"]["models"][k]
                    for value, field in (
                        (rmse, "rmse"),
                        (mae, "mae"),
                        (bias, "bias"),
                        (rmse.mean(), "equal_rmse"),
                    ):
                        np.testing.assert_allclose(
                            value, metric[field], rtol=0, atol=1e-12
                        )
                        count += 1
    print(count, "paired error arrays or averages independently checked")


if __name__ == "__main__":
    if "assemble" in sys.argv:
        archive()
    verify()
