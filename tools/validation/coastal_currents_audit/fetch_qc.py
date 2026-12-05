"""Bounded fixed-window HFR quality reread; preserve bytes and verify association."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file

VARIABLES = ("water_u", "water_v", "DOPx", "DOPy", "hdop", "number_of_sites", "number_of_radials")
BASE = "https://coastwatch.pfeg.noaa.gov/erddap"


def stamp(t):
    return datetime.fromtimestamp(float(t), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_url(url, limit=80_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "FDMR-coastal-observation-audit/1.0"}), timeout=180) as r:
        body = r.read(limit + 1)
    if len(body) > limit:
        raise ValueError("bounded response exceeded")
    return body


def clean(var):
    a = np.asarray(var[:], dtype=float).copy()
    for k in ("_FillValue", "missing_value"):
        if hasattr(var, k):
            a[a == float(getattr(var, k))] = np.nan
    return a


def text_attr(x):
    return x.decode() if isinstance(x, bytes) else str(x)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--plan", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    raw_plan = args.plan.read_bytes()
    plan = json.loads(raw_plan)
    (args.output / "plan.json").write_bytes(raw_plan)
    start, end = (datetime.fromisoformat(s).timestamp() for s in plan["window"])
    with np.load(args.cache, allow_pickle=False) as c:
        t = c["t"].copy()
        use = (t >= start) & (t <= end)
        t, lat, lon = t[use], c["lat"].copy(), c["lon"].copy()
        old_u, old_v = c["u"][use].copy(), c["v"][use].copy()
    assert len(t) and np.all(np.diff(t) == 3600) and np.all(t % 3600 == 0)
    axes = f"[({stamp(t[0])}):1:({stamp(t[-1])})][({lat[0]:.10f}):1:({lat[-1]:.10f})][({lon[0]:.10f}):1:({lon[-1]:.10f})]"
    query = ",".join(k + axes for k in VARIABLES)
    url = BASE + "/griddap/ucsdHfrW2.nc?" + urllib.parse.quote(query, safe="[],():")
    receipt = {"plan_sha256": hashlib.sha256(raw_plan).hexdigest(), "cache_sha256": hashlib.sha256(args.cache.read_bytes()).hexdigest(),
               "attempted_at_utc": stamp(time.time()), "url": url, "actual_requested_range": [stamp(t[0]), stamp(t[-1])],
               "association_scope": "exact scientific-window intersection with primary archive", "status": "running"}
    rp = args.output / "receipt.json"
    rp.write_text(json.dumps(receipt, indent=2))
    try:
        metadata = read_url(BASE + "/info/ucsdHfrW2/index.json", 1_000_000)
        (args.output / "metadata.json").write_bytes(metadata)
        body = read_url(url)
        (args.output / "raw.nc").write_bytes(body)
        receipt.update(payload_sha256=hashlib.sha256(body).hexdigest(), payload_bytes=len(body), metadata_sha256=hashlib.sha256(metadata).hexdigest())
        with netcdf_file(io.BytesIO(body), mmap=False) as f:
            rt, rl, rn = (clean(f.variables[k]) for k in ("time", "latitude", "longitude"))
            assert text_attr(f.variables["time"].units) == "seconds since 1970-01-01T00:00:00Z"
            for k in ("water_u", "water_v"):
                assert text_attr(f.variables[k].units) == "m s-1"
            assert np.array_equal(rt, t) and np.array_equal(rl, lat) and np.array_equal(rn, lon), "exact UTC/grid gate failed"
            data = {k: clean(f.variables[k]) for k in VARIABLES}
            assert all(a.shape == old_u.shape for a in data.values())
            attrs = {k: {a: text_attr(getattr(f.variables[k], a)) for a in ("units", "cell_methods", "comment") if hasattr(f.variables[k], a)} for k in VARIABLES}
        equal_u = (data["water_u"] == old_u) | (np.isnan(data["water_u"]) & np.isnan(old_u))
        equal_v = (data["water_v"] == old_v) | (np.isnan(data["water_v"]) & np.isnan(old_v))
        finite = np.isfinite(old_u) & np.isfinite(old_v)
        geom = np.isfinite(data["hdop"]) & (data["hdop"] >= 0)
        result = {"shape": list(old_u.shape), "u_different_values_or_masks": int((~equal_u).sum()),
                  "v_different_values_or_masks": int((~equal_v).sum()), "primary_association_gate_passed": bool(equal_u.all() and equal_v.all()),
                  "primary_finite_pairs": int(finite.sum()), "primary_with_hdop": int((finite & geom).sum()),
                  "primary_hdop_lt_1_25": int((finite & geom & (data["hdop"] < 1.25)).sum()),
                  "primary_hdop_lt_10": int((finite & geom & (data["hdop"] < 10)).sum()), "variable_attributes": attrs}
        # Always preserve reread, even when its source revision differs from the primary.
        np.savez_compressed(args.output / "qc.npz", t=rt, lat=rl, lon=rn, **data)
        (args.output / "association.json").write_text(json.dumps(result, indent=2, allow_nan=False))
        receipt.update(status="success", completed_at_utc=stamp(time.time()), primary_association_gate_passed=result["primary_association_gate_passed"])
    except Exception as exc:
        receipt.update(status="failed", completed_at_utc=stamp(time.time()), error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        rp.write_text(json.dumps(receipt, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
