"""Acquire the frozen radar restoration checks without altering any model."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from fdmr_adapters import hfradar


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def epoch(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def describe(c):
    paired = np.isfinite(c.u) & np.isfinite(c.v)
    return {"window": [float(c.t[0]), float(c.t[-1])], "shape": list(c.u.shape), "finite_vectors": int(paired.sum()),
            "possible_vectors": paired.size, "hours_with_vectors": int(paired.any(axis=(1, 2)).sum()),
            "cells_with_vectors": int(paired.any(axis=0).sum()), "latest_finite": float(c.t[paired.any(axis=(1, 2))][-1]) if paired.any() else None,
            "quality": {key: {"finite": int(np.isfinite(value).sum()),
                               "quantiles": np.quantile(value[np.isfinite(value)], [0, .5, 1]).tolist() if np.isfinite(value).any() else None}
                        for key, value in (c.quality or {}).items()}}


def index(reference, actual, tolerance):
    distances = np.abs(reference[:, None]-actual[None, :])
    near = distances <= tolerance
    if not np.all(near.sum(axis=1) == 1):
        raise ValueError("Reference coordinate/time not uniquely represented in live subset")
    return near.argmax(axis=1)


def parity(old, new):
    ti = index(old.t, new.t, .01)
    yi = index(old.lat, new.lat, .00001)
    xi = index(old.lon, new.lon, .00001)
    u, v = new.u[np.ix_(ti, yi, xi)], new.v[np.ix_(ti, yi, xi)]
    before = np.isfinite(old.u) & np.isfinite(old.v)
    after = np.isfinite(u) & np.isfinite(v)
    common = before & after
    du, dv = u[common]-old.u[common], v[common]-old.v[common]
    max_error = float(max(np.max(np.abs(du)), np.max(np.abs(dv)))) if common.any() else None
    mask_changes = int(np.count_nonzero(before != after))
    return {"reference_hours": len(old.t), "reference_cells": len(old.lat)*len(old.lon), "common_finite_vectors": int(common.sum()),
            "finite_mask_changes": mask_changes, "new_only_finite": int((after & ~before).sum()),
            "old_only_finite": int((before & ~after).sum()), "max_component_error_ms": max_error,
            "vector_rmse_ms": float(np.sqrt(np.mean(du*du+dv*dv))) if common.any() else None,
            "pass": mask_changes == 0 and max_error is not None and max_error <= .000001}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out/"raw").mkdir()
    plan = json.loads(args.plan.read_text())
    preparation = {"plan_sha256": sha(args.plan), "adapter_sha256": sha(hfradar.__file__), "runner_sha256": sha(__file__),
                   "started_at": time.time(), "frozen_inputs": []}
    for c in plan["historical_caches"]:
        actual = sha(c["path"])
        if actual != c["sha256"]:
            raise ValueError("Frozen historical cache changed")
        preparation["frozen_inputs"].append({"path": c["path"], "sha256": actual})
    write(out/"preparation.json", preparation)
    requests = []
    original_request = hfradar.http.request

    def capture(url, **kwargs):
        rec = {"index": len(requests), "url": url, "started_at": time.time(), "request_options": kwargs}
        requests.append(rec)
        try:
            payload = original_request(url, **kwargs)
            raw = out/"raw"/f"request-{rec['index']:02d}.nc.gz"
            raw.write_bytes(gzip.compress(payload, mtime=0))
            rec.update({"success": True, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
                        "file": raw.relative_to(out).as_posix(), "compressed_sha256": sha(raw)})
            return payload
        except Exception as error:
            rec.update({"success": False, "error": str(error)})
            raise
        finally:
            rec["elapsed_s"] = time.time()-rec["started_at"]
            write(out/"requests.json", requests)

    hfradar.http.request = capture
    results = {"historical": [], "fresh": [], "legacy": [], "scope": plan["scope"], "provider_histories_merged": False}
    start, end = map(epoch, plan["historical_window_utc"])
    for case in plan["historical_caches"]:
        rec = {"name": case["name"]}
        try:
            with np.load(case["path"]) as z:
                keep = (z["t"] >= start) & (z["t"] <= end)
                old = hfradar.Currents(z["t"][keep], z["lat"], z["lon"], z["u"][keep], z["v"][keep])
            np.savez_compressed(out/(case["name"]+"-frozen-subset.npz"), t=old.t, lat=old.lat, lon=old.lon, u=old.u, v=old.v)
            dy, dx = float(np.diff(old.lat).max()), float(np.diff(old.lon).max())
            box = (float(old.lat.min()-dy), float(old.lat.max()+dy), float(old.lon.min()-dx), float(old.lon.max()+dx))
            new = hfradar.fetch_window(plan["providers"]["primary"], "hfradar_uswc_2km", box, start, end)
            rec.update({"acquired": True, "request": len(requests)-1, "coverage": describe(new), "parity": parity(old, new)})
        except Exception as error:
            rec.update({"acquired": False, "error": str(error)})
        results["historical"].append(rec)
        write(out/"results.json", results)
    start, end = map(epoch, plan["fresh_window_utc"])
    for case in plan["fresh_products"]:
        rec = {"name": case["name"], "dataset": case["dataset"]}
        try:
            value = hfradar.fetch_window(plan["providers"]["primary"], case["dataset"], case["box"], start, end)
            rec.update({"acquired": True, "request": len(requests)-1, "coverage": describe(value),
                        "freshness": hfradar.freshness(value, plan["freshness"]["maximum_age_hours"])})
        except Exception as error:
            rec.update({"acquired": False, "error": str(error)})
        results["fresh"].append(rec)
        write(out/"results.json", results)
    for case in plan["fresh_products"]:
        dataset = "ucsdHfrW500" if case["dataset"].endswith("500m") else "ucsdHfrW2"
        rec = {"name": case["name"], "dataset": dataset}
        try:
            value = hfradar.fetch_window(plan["providers"]["legacy"], dataset, case["box"], start, end, provider="erddap")
            rec.update({"acquired": True, "request": len(requests)-1, "coverage": describe(value),
                        "freshness": hfradar.freshness(value, plan["freshness"]["maximum_age_hours"])})
        except Exception as error:
            rec.update({"acquired": False, "error": str(error)})
        results["legacy"].append(rec)
        write(out/"results.json", results)
    results["complete"] = True
    results["completed_at"] = datetime.now(timezone.utc).isoformat()
    results["elapsed_s"] = time.time()-preparation["started_at"]
    write(out/"results.json", results)
    files = {p.relative_to(out).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size} for p in sorted(out.rglob("*")) if p.is_file()}
    if any(item["bytes"] > 8_000_000 for item in files.values()):
        raise ValueError("Evidence exceeds public notebook artifact cap")
    write(out/"manifest.json", {"files": files, "plan_sha256": preparation["plan_sha256"]})
    print(json.dumps(results), flush=True)


if __name__ == "__main__":
    main()
