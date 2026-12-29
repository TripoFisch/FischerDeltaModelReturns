"""Independent clock and error audit from compact published extracts. Needs only NumPy."""

import hashlib
import json
from pathlib import Path

import numpy as np


def check(sample):
    raw = np.load(f"{sample}-inputs.npz")
    level = np.load(f"{sample}-levels.npz")
    all_scores = json.loads(Path(f"orbit-{sample}-scores.json").read_bytes())["main"]
    currents = json.loads(Path(f"{sample}-vectors.json").read_bytes())
    base = f"{2023 if sample == 'develop' else 2024}-04-02T09"
    anchor = np.datetime64(base, "s").astype(int)
    select = (level["t"] - anchor) % (72 * 3600) == 0
    targets = level["t"][select, None] + 3600 * np.arange(1, 337)
    indices = np.searchsorted(raw["t"], targets)
    np.testing.assert_array_equal(raw["t"][indices], targets)
    count = 0
    for key, (first, last) in {
        "whole": (1, 336),
        "short": (1, 48),
        "middle": (49, 168),
        "week2": (169, 336),
        "day14": (313, 336),
    }.items():
        sl = slice(first - 1, last)
        y = raw["obs"][indices][:, sl]
        mask = np.isfinite(y) & np.isfinite(raw["external"][indices][:, sl])
        mask &= (mask.sum(axis=1) >= 0.90 * y.shape[1])[:, None]
        np.testing.assert_array_equal(mask.sum(axis=(0, 1)), all_scores[key]["pairs"])
        for method in ("control", "long", "secondary", "published"):
            x = (
                raw["external"][indices]
                if method == "published"
                else level[method][select]
            )
            e = np.where(mask, x[:, sl] - y, np.nan)
            expected = all_scores[key]["models"][
                "long_both" if method == "secondary" else method
            ]
            np.testing.assert_allclose(
                np.sqrt(np.nanmean(e**2, axis=(0, 1))), expected["rmse"]
            )
            count += 7
        for code, scores in currents.items():
            if key not in scores.get("main", {}):
                continue
            with np.load(f"{sample}-{code}.npz") as vector:
                idx = vector["indices"][:, sl]
                rows = raw[code][idx]
                age = rows[:, :, 0] - vector["t"][:, None]
                assert np.all(
                    (age[idx >= 0] > (first - 1) * 3600)
                    & (age[idx >= 0] <= last * 3600)
                )
                for test in ("main", "vertical"):
                    ok = (idx >= 0) & np.isfinite(rows[:, :, 1:3]).all(axis=2)
                    if test == "vertical":
                        ok &= (rows[:, :, 5] == 1) & np.isfinite(rows[:, :, 3:5]).all(
                            axis=2
                        )
                    ok &= (ok.sum(axis=1) >= 0.70 * idx.shape[1])[:, None]
                    assert ok.sum() == scores[test][key]["pairs"]
                    if ok.any():
                        diff = vector["mixed"][:, sl][ok] - rows[:, :, 1:3][ok]
                        err = np.sqrt(np.mean(np.sum(diff**2, axis=1)))
                        np.testing.assert_allclose(
                            err, scores[test][key]["models"]["mixed"]["rmse"]
                        )
                        count += 1
    print(sample, count, "trace RMSE checks passed")


if __name__ == "__main__":
    for name, expected in json.loads(Path("receipts.json").read_bytes())[
        "traces"
    ].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    for phase in ("develop", "transfer"):
        check(phase)
