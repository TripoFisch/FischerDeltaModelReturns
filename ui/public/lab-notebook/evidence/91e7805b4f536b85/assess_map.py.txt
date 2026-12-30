"""Compare only records already covered by the seven archived weather replays."""

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from evaluate import metric
from memory import ARCHIVE, digest, readings
from review_map import BANDS, DAYS, MODES, analyze, report
from surface import AIR, REF, SITES, load


def compare(folder, day, db):
    meta = load(folder / (day + ".json"))
    baseline = load(REF)
    prior = baseline["cases"][day]["eligible"]
    paired = baseline["cases"][day]["paired"]
    receipts = baseline["receipts"][day]
    for k in ("issue", "water", "weather", "full_h"):
        assert meta[k] == receipts[k]
    origin = meta["issue"]
    results = {k: {} for k in BANDS}
    with np.load(folder / (day + ".npz"), allow_pickle=False) as raw:
        t = raw["times"]
        assert raw["sites"].tolist() == list(SITES) and np.all(np.diff(t) == 900) and t[0] == origin + 900
        values = {k: raw[k] for k in MODES if k != "base"}
    cutoff = min(int(t[-1]), origin + int(meta["full_h"] * 3600))
    for j, site in enumerate(SITES):
        obs = readings(db, site, origin - 25 * 3600, cutoff)
        start = max((k for k in obs if k <= origin), default=None)
        after = np.array([k for k in obs if k > origin], dtype=np.int64)
        if len(after) < 48:
            continue
        idx = np.searchsorted(t, after)
        np.testing.assert_array_equal(t[idx], after)
        y = np.array([obs[k][0] for k in after])
        errors = {m: v[idx, j].astype(float) - y for m, v in values.items()}
        if start is not None:
            errors["hold"] = obs[start][0] - y
        for label, (i, h) in BANDS.items():
            mask = (after > origin + i * 3600) & (after <= origin + h * 3600)
            if mask.any():
                original = prior[label][site]
                row = results[label][site] = {m: metric(error[mask]) for m, error in errors.items()}
                assert original["TL"] == row["TL"] and original.get("hold") == row.get("hold")
                assert paired[label][site]["TL"] == row["without"]
                assert paired[label][site]["base"] == original["base"]
                row["base"] = original["base"]
    for name in BANDS:
        assert prior[name].keys() == results[name].keys()
    return meta, results


def full(folder, archive):
    assert digest(archive) == ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    result = {
        "controls_sha256": digest(REF),
        "air_sha256": AIR,
        "thermometers_sha256": ARCHIVE,
        "cases": {},
        "receipts": {},
    }
    try:
        for day in DAYS:
            result["receipts"][day], result["cases"][day] = compare(folder, day, db)
    finally:
        db.close()
    result["summary"] = analyze(result)
    report(result["summary"])
    (folder / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    full(*map(Path, sys.argv[1:]))
