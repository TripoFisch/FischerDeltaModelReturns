"""Aperture at the western terrain constriction against observed overflow width."""

import json
import sys
from pathlib import Path

import numpy as np
from checksources import DR, SEC, load, save
from fetch import digest
from scipy.ndimage import maximum_filter1d
from sill import BLOCK, FLAT, threshold


def sample(a):
    return [float(v) for v in np.percentile(a, [0, 25, 50, 75, 100])]


def assess(tile, mode, scale):
    # Horizontal terrain strips provide an upper bound on a connected
    # multi-lane traversable width. Different rows need not align.
    local = maximum_filter1d(tile, size=scale, axis=1, mode="constant", cval=BLOCK)
    rowmin = local.min(axis=1)
    pass_level = threshold(tile, scale, False)
    assert pass_level >= rowmin.max()
    critical = np.flatnonzero(rowmin == max(rowmin)) - len(tile) // 2
    on_axis = tile[len(tile) // 2]
    narrow = int(np.argmax(rowmin))
    xp = np.flatnonzero(local[narrow] <= pass_level)
    assert len(xp) > 0
    plateau = sample((xp - tile.shape[1] - 90).astype(float))
    pairs = load(SEC, "parallel.json")["paired"]["records"]
    plans = load(SEC, "opening.json")["plans"]
    raw = {}
    for key, r in pairs.items():
        train = [v for v in pairs.values() if v["fold"] != r["fold"]]
        h0 = plans[r["fold"]]["gates"]["linear_sparse"]["lower"]
        assert key not in plans[r["fold"]]["training"]
        part = r["parts"][1]
        survey = float(part["position"][0]) * 0.3048
        assert part["position"][1] == "ft"
        target = part["width"]
        estimates = {
            "constant": float(np.median([v["parts"][1]["width"] for v in train]))
        }
        dy = r["level"] - h0
        for label, v in [("terrain", 0.0), ("minus", -0.1), ("plus", 0.1)]:
            wet = tile <= pass_level + 100 * (dy + v)
            estimates[label] = int(wet.sum(axis=1).min())
            if label == "terrain":
                estimates["removed"] = int((wet & (tile != FLAT)).sum(axis=1).min())
                estimates["center"] = int((on_axis <= pass_level + 100 * dy).sum())
        raw[key] = {
            "measured": target,
            "stage_increment": dy,
            "survey_downstream_m": survey,
            "nearest_critical_m": float(np.min(abs(critical - survey))),
            "pred": estimates,
            "beyond": target > tile.shape[1],
            "quality": r["rating"],
        }
    metrics = {}
    for group, rows in [
        ("all", list(raw.values())),
        ("bounded", [r for r in raw.values() if not r["beyond"]]),
        ("quality", [r for r in raw.values() if r["quality"] != "Poor"]),
    ]:
        if not rows:
            continue
        errors = {}
        for kind in rows[0]["pred"]:
            e = np.array([r["pred"][kind] - r["measured"] for r in rows])
            errors[kind] = float(np.mean(abs(e)))
        metrics[group] = {"n": len(rows), "errors": errors}
    print(
        mode,
        scale,
        pass_level,
        "critical",
        len(critical),
        sample(critical),
        "dx",
        plateau,
        "errors",
        metrics["all"],
    )
    return {
        "width": int(tile.shape[1]),
        "pass_cm": pass_level,
        "critical_cm": int(max(rowmin)),
        "critical_rows": len(critical),
        "critical_dy_m": sample(critical),
        "dx_m": plateau,
        "row_min_cm": sample(rowmin),
        "records": raw,
        "metrics": metrics,
    }


def run(source, target, boundary, out):
    receipt = json.loads((out / "thresholds.json").read_bytes())
    assert (
        digest(target / "bare.npz")
        == load(DR, "survey.json")["sha256"]["bare.npz"]
        == receipt["source"]
    )
    x, y = map(round, receipt["station_pixel"])
    with np.load(target / "bare.npz") as a:
        z = np.rint(a["z"] * 100).astype(np.int16)
    all_cases = {}
    for h in (300, 600):
        for width in (1400, 1000):
            tile = z[y - h : y + h, x - width : x - 90]
            assert tile.shape == (2 * h, width - 90)
            mode = f"{2 * h}_{width}"
            all_cases[mode] = {
                str(scale): assess(tile, mode, scale) for scale in (30, 60)
            }
    save(out / "ridge.json", all_cases)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
