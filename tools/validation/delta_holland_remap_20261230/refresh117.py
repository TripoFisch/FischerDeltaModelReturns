"""Reconstruct the earlier supply from verified, time-limited inlet records only."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import boundaries
import numpy as np
import remap117
from fdmr_plugins.dsm2.sediment import ssc_from_turbidity
from predecessor import PREFIX, history
from sources117 import ROOT, delta, digest

CASES = {"renewed": "history", "short": "matched"}


def rebuild(src, join, cfg, archive):
    db = boundaries.Archive(archive)
    start = int(src["issue"]) + 900
    n = 1 + (int(join) - start) // 900
    direct = np.arange(n) * 900 + start
    assert start < join and direct[-1] <= join < direct[-1] + 900
    offset = (start - src["start"]) // 900
    info = {}
    updated = {k: list(x) for k, x in src["ssc"].items()}
    with patch.object(boundaries, "ISSUE", int(join)):
        for row in cfg["sediment"]["water"]:
            assert row["site"] not in {c["site"] for c in cfg["sediment_checks"]}
            key = row["name"]
            sensors = [row["parameter"]] + (
                [row["mean_with"]] if "mean_with" in row else []
            )
            candidates = []
            counts = {}
            for sensor in sensors:
                param = {**row, "parameter": sensor}
                values = delta.grid(db, param, start, n, int(join))
                rows = db.values(
                    row["source"],
                    row["site"],
                    sensor,
                    start,
                    int(join) + 1,
                    present=True,
                )
                counts[sensor] = len({r.t for r in rows}.intersection(direct.tolist()))
                candidates.append(values)
            values = updated[key]
            held = float(values[offset])
            assert len(set(values[offset : offset + n])) == 1
            valid = 0
            for i, samples in enumerate(zip(*candidates, strict=True)):
                if None in samples:
                    continue
                x = float(np.mean(samples))
                if "relation" in row:
                    r = row["relation"]
                    x = ssc_from_turbidity(x, r["a"], r["b"])
                if not (np.isfinite(x) and x >= 0.0):
                    raise ValueError("Unusable prescribed observation")
                values[i + offset] = x
                valid += 1
            values[offset + n] = values[offset + n - 1]
            info[key] = {
                "exact_time_samples": counts,
                "ticks": n,
                "observed_or_interpolated": valid,
                "unchanged_gaps": n - valid,
                "held_mg_l": held,
                "new_mean_mg_l": float(np.mean(values[offset : offset + n])),
            }
    db.db.close()
    assert db.latest <= int(join)
    audit = {
        "inlets": info,
        "cutoff": int(join),
        "latest": int(db.latest),
        "later_retrieval_seen": bool(db.retrieved_later),
    }
    print("renewal", audit, flush=True)
    return {**src, "ssc": updated}, audit


def run(w, previous, folder, archive, day):
    if day not in PREFIX:
        raise ValueError("Unverified date")
    pin = ROOT / "tools/validation/delta_heat_mud_20261230/results.json"
    if digest(archive) != json.loads(pin.read_bytes())["inputs"]["gauges_sha256"]:
        raise ValueError("Unverified observation archive")

    def update(src, t, cfg):
        return rebuild(src, t, cfg, archive)

    with patch.object(remap117, "MODES", tuple(CASES)):
        for key, mode in CASES.items():
            state, bed, details = history(w, day, mode, refresh=update)
            remap117.replay(w, previous, folder, day, key, state, bed, details)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
