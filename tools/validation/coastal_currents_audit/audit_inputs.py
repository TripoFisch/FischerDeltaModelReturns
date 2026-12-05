"""Read-only inventories of retained radar and ROMS native-level observations."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def receipt(path: Path) -> dict:
    return {"path": str(path), "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def iso(t: float) -> str:
    return datetime.fromtimestamp(float(t), UTC).isoformat()


def radar(path: Path) -> dict:
    with np.load(path, allow_pickle=False) as z:
        t, lat, lon = (z[k] for k in ("t", "lat", "lon"))
        u, v = (np.asarray(z[k], dtype=float) for k in ("u", "v"))
        assert u.shape == v.shape == (len(t), len(lat), len(lon))
        assert np.all(np.diff(t) > 0) and np.all(np.isfinite(t))
        finite = np.isfinite(u) & np.isfinite(v)
        out = {**receipt(path), "keys": list(z.files), "shape": list(u.shape),
               "utc_range": [iso(t[0]), iso(t[-1])],
               "off_hour_times": int(np.count_nonzero(t % 3600)),
               "missing_hour_stamps": round((t[-1] - t[0]) / 3600) + 1 - len(t),
               "finite_vector_pairs": int(finite.sum()), "possible_pairs": int(finite.size),
               "cells_with_any": int(np.count_nonzero(finite.any(axis=0))),
               "cells_with_half_or_more": int(np.count_nonzero(finite.mean(axis=0) >= .5)),
               "speed_max_m_s": float(np.hypot(u[finite], v[finite]).max()),
               "velocity_nonfinite_disagreement": int(np.count_nonzero(np.isfinite(u) != np.isfinite(v))),
               "cadence_seconds": dict(zip(*[a.tolist() for a in np.unique(np.diff(t), return_counts=True)], strict=True))}
    status = path.with_suffix(".status.json")
    if status.exists():
        out["fetch_receipt"] = {**receipt(status), "contents": json.loads(status.read_text())}
    return out


def levels(path: Path, start: int, end: int) -> dict:
    """Inspect packed pre-transform faces, not already-diluted rho values."""
    gp = path / "grid.npz"
    with np.load(gp, allow_pickle=False) as g:
        masks = {k: np.asarray(g[k], dtype=bool) for k in ("mask_u", "mask_v", "mask_rho")}
        h, sw, cs, hc, transform = (g[k] for k in ("h", "s_w", "Cs_w", "hc", "Vtransform"))
        grid_keys = list(g.files)
    counts = {"u_wet_faces": 0, "v_wet_faces": 0, "u_missing_wet_faces": 0,
              "v_missing_wet_faces": 0, "wet_zeta": 0, "missing_wet_zeta": 0}
    files, top_thickness = [], []
    for p in sorted(path.glob("*.npz")):
        if p.name == "grid.npz":
            continue
        with np.load(p, allow_pickle=False) as z:
            t = int(z["time"])
            if not start <= t <= end:
                continue
            files.append({**receipt(p), "time": t})
            for key in ("u", "v"):
                a = z[key]
                mask = np.broadcast_to(masks[f"mask_{key}"], a.shape)
                missing = (a == -32768) if a.dtype.kind in "iu" else ~np.isfinite(a)
                counts[f"{key}_wet_faces"] += int(mask.sum())
                counts[f"{key}_missing_wet_faces"] += int(np.count_nonzero(mask & missing))
            zeta = np.asarray(z["zeta"], dtype=float)
            wet = masks["mask_rho"]
            counts["wet_zeta"] += int(wet.sum())
            counts["missing_wet_zeta"] += int(np.count_nonzero(wet & ~np.isfinite(zeta)))
            # Native top-cell geometric thickness, independent direct ROMS formula.
            s, c = float(sw[-2]), float(cs[-2])
            if int(transform) == 2:
                zi = zeta + (zeta + h) * (float(hc) * s + h * c) / (float(hc) + h)
            elif int(transform) == 1:
                z0 = float(hc) * s + (h - float(hc)) * c
                zi = z0 + zeta * (1 + z0 / h)
            else:
                raise ValueError("unsupported ROMS Vtransform")
            top_thickness.extend((zeta - zi)[wet & np.isfinite(zeta)].tolist())
    a = np.asarray(top_thickness)
    return {"grid": {**receipt(gp), "keys": grid_keys}, "files": files,
            "file_count": len(files), "counts": counts,
            "top_cell_thickness_m": {"min": float(a.min()), "median": float(np.median(a)),
                                     "max": float(a.max()), "fraction_above_1m": float(np.mean(a > 1)),
                                     "fraction_above_2m": float(np.mean(a > 2))} if a.size else None,
            "scope": "Mutable runner cache at audit time; raw packed fields, no outcomes or corrections. File hashes bind the inspected bytes."}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--radar", type=Path, action="append", default=[])
    p.add_argument("--levels", type=Path)
    p.add_argument("--store", type=Path)
    p.add_argument("--start", default="2026-11-21T00:00:00+00:00")
    p.add_argument("--end", default="2026-12-05T00:00:00+00:00")
    a = p.parse_args()
    out = {"recorded_at_utc": datetime.now(UTC).isoformat(), "radar": [radar(f) for f in a.radar]}
    if a.levels:
        out["levels"] = levels(a.levels, int(datetime.fromisoformat(a.start).timestamp()), int(datetime.fromisoformat(a.end).timestamp()))
    if a.store:
        start, end = (int(datetime.fromisoformat(s).timestamp()) for s in (a.start, a.end))
        db = sqlite3.connect(a.store.as_uri() + "?mode=ro", uri=True)
        db.execute("PRAGMA query_only=ON")
        out["store"] = {"path": str(a.store), "window": [a.start, a.end],
                        "source_parameter_inventory": db.execute("SELECT source,parameter,unit,count(*) FROM series GROUP BY source,parameter,unit").fetchall(),
                        "selected_coastal_series": []}
        selected = db.execute("SELECT id,source,site,parameter,unit FROM series WHERE parameter LIKE '%current%' OR parameter LIKE '%velocity%' OR (source='ndbc' AND site IN ('46026','46012','46013')) OR (source='noaa-tides' AND parameter='water_level')").fetchall()
        for sid, source, site, parameter, unit in selected:
            stats = db.execute("SELECT count(value),min(t),max(t),min(fetched_at),max(fetched_at) FROM obs WHERE series_id=? AND t>=? AND t<=?", (sid, start, end)).fetchone()
            out["store"]["selected_coastal_series"].append({"source": source, "site": site, "parameter": parameter, "unit": unit,
                                                            "finite_count": stats[0], "first": stats[1], "last": stats[2],
                                                            "first_fetch": stats[3], "last_fetch": stats[4]})
        db.close()
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
