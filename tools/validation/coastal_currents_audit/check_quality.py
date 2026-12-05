"""Independent finite-support check of both fixed HFR geometry screens."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np


def check(path: Path, plan_path: Path) -> dict:
    z = dict(np.load(path, allow_pickle=False))
    plan = json.loads(plan_path.read_text())
    t, lat, lon = z["t"], z["lat"], z["lon"]
    assert np.all(np.diff(t) == 3600) and np.all(t % 3600 == 0)
    assert z["water_u"].shape == z["water_v"].shape == (len(t), len(lat), len(lon))
    finite = np.isfinite(z["water_u"]) & np.isfinite(z["water_v"])
    hdop = z["hdop"]
    valid = np.isfinite(hdop) & (hdop >= 0)
    lon, lat = np.meshgrid(lon, lat)
    rows = []
    for block in [{"id": "all", "start": plan["inputs"]["start_utc"], "end": plan["inputs"]["end_utc"]}, *plan["blocks"]]:
        start, end = (datetime.fromisoformat(block[k]).timestamp() for k in ("start", "end"))
        time_mask = (t >= start) & (t < end)
        for name, (s, n, w, e) in plan["regions"].items():
            cells = (lat >= s) & (lat <= n) & (lon >= w) & (lon <= e)
            mask = finite & time_mask[:, None, None] & cells[None]
            rows.append({"block": block["id"], "region": name, "finite_pairs": int(mask.sum()),
                         "hdop_available": int((mask & valid).sum()),
                         "hdop_lt_1_25": int((mask & valid & (hdop < 1.25)).sum()),
                         "hdop_lt_10": int((mask & valid & (hdop < 10)).sum())})
    stats = {}
    for key in ("DOPx", "DOPy", "hdop", "number_of_sites", "number_of_radials"):
        a = z[key][finite]
        good = a[np.isfinite(a)]
        stats[key] = {"finite_count": len(good), "min_p50_p95_max": np.quantile(good, [0, .5, .95, 1]).tolist()}
    reconstructed = np.hypot(z["DOPx"], z["DOPy"])
    good = finite & np.isfinite(reconstructed) & np.isfinite(hdop)
    return {"qc_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "model_plan_sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(),
            "screen_counts": rows, "quality_distribution_on_finite_vectors": stats,
            "max_abs_hdop_minus_component_hypot": float(abs(hdop[good] - reconstructed[good]).max()),
            "all_finite_vectors_retained_by_both_screens": bool(np.all(valid[finite] & (hdop[finite] < 1.25))),
            "interpretation": "If both screens retain every finite observation in the original region/time grid, they also retain every candidate-common subset: all matched model scores are exactly unchanged. This does not establish other QARTOD tests or independent forecast skill."}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--qc", type=Path, required=True)
    p.add_argument("--model-plan", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(json.dumps(check(a.qc, a.model_plan), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
