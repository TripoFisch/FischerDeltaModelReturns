"""Fixed, auditable MRZ research controls; no production adapter changes."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

VARIANTS = {
    "hourly_legacy_rebuilt": ("H", 3600, "legacy"),
    "hourly_range_only": ("H", 3600, "range"),
    "event_gap_aware_500": ("E", 900, "gap-aware"),
    "event_range_only": ("E", 900, "range"),
}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def utc(label):
    return int(datetime.strptime(label.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()) + 28800


def load_primary(folder, expected_manifest):
    manifest = json.loads((folder/"manifest.json").read_text())
    if sha(folder/"manifest.json") != expected_manifest:
        raise ValueError("primary manifest differs from fixed plan")
    grouped = {"H": {}, "E": {}}
    receipts = {}
    for item in manifest:
        query = parse_qs(urlparse(item["url"]).query)
        if query.get("Stations") != ["MRZ"] or query.get("SensorNums") != ["100"]:
            continue
        path = folder/item["file"]
        if item["status"] != 200 or sha(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise ValueError("primary acquisition failed or bytes changed")
        duration = query["dur_code"][0]
        if duration not in grouped:
            raise ValueError("undeclared MRZ cadence")
        receipts[item["file"]] = item
        for row in json.loads(path.read_text()):
            if row["stationId"] != "MRZ" or row["SENSOR_NUM"] != 100 or row["durCode"] != duration:
                raise ValueError("primary row identity differs")
            if row["units"].strip().upper() != "US/CM":
                raise ValueError("primary conductivity unit differs")
            t = utc(row["date"])
            cadence = 3600 if duration == "H" else 900
            if t % cadence:
                raise ValueError("primary observation is off its declared native grid")
            if t in grouped[duration] and grouped[duration][t] != row:
                raise ValueError("conflicting duplicate primary readings")
            grouped[duration][t] = row
    if any(not rows for rows in grouped.values()):
        raise ValueError("missing declared hourly/event primary data")
    return grouped, receipts


def prepare(rows, cadence, mode, threshold=500., max_bridge=21600):
    """Preserve each original QA decision and every native filled slot."""
    if mode not in ("legacy", "gap-aware", "range") or cadence not in (900, 3600):
        raise ValueError("unsupported fixed source preparation")
    decisions, valid = {}, {}
    for t, row in sorted(rows.items()):
        if t % cadence:
            raise ValueError("off-native-grid reading")
        flag = str(row.get("dataFlag") or "").strip()
        if flag:
            raise ValueError(f"uninterpreted primary flag {flag!r} at {t}; raw data preserved, replay stopped")
        try:
            value = float(row.get("value"))
        except (ValueError, TypeError):
            value = np.nan
        hard = "missing" if not np.isfinite(value) or value in (-9999., -9998., -9997.) else (
            "outside_range" if not 1 <= value <= 60000 else "range_pass")
        decisions[t] = {"utc": t, "date": row["date"], "obsDate": row.get("obsDate"),
            "source_value": float(value) if np.isfinite(value) else None,
            "source_flag": row.get("dataFlag"), "hard_check": hard,
            "spike_check": "not_evaluated_hard_failure", "retained": hard == "range_pass",
            "scientific_status": "preliminary; blank provider flag is not QA approval"}
        if hard == "range_pass":
            valid[t] = value
    ordered = sorted(valid)
    kept = dict(valid)
    for i, t in enumerate(ordered):
        decision = decisions[t]
        if i == 0 or i == len(ordered)-1:
            decision["spike_check"] = "not_evaluated_endpoint"
            continue
        before, after = ordered[i-1], ordered[i+1]
        exact = t-before == cadence and after-t == cadence
        decision["neighbor_times"] = [before, after]
        decision["neighbor_values"] = [valid[before], valid[after]]
        decision["native_neighbors_exact"] = exact
        if mode != "legacy" and not exact:
            decision["spike_check"] = "not_evaluated_cadence_gap"
            continue
        a, b = valid[t]-valid[before], valid[t]-valid[after]
        suspect = (a > threshold and b > threshold) or (a < -threshold and b < -threshold)
        decision["spike_check"] = "suspect_inherited_threshold" if suspect else "threshold_not_exceeded"
        if suspect and mode != "range":
            decision["retained"] = False
            del kept[t]
    if not kept:
        raise ValueError("no retained primary values")
    # Preserve actual legacy rule parity, including its gap-agnostic neighbors.
    if mode == "legacy":
        from fdmr_adapters.cdec import screen
        from fdmr_store import Value
        actual = {v.t: v.value for v in screen([Value(t, valid[t], None) for t in ordered], 1., 60000., threshold)}
        if actual != kept:
            raise ValueError("legacy screening does not reproduce production rule")
    stamps = np.arange(min(rows), max(rows)+1, cadence, dtype=np.int64)
    times = np.array(sorted(kept), dtype=np.int64)
    values = np.array([kept[int(t)] for t in times])
    result, filled = [], []
    for t in stamps:
        t = int(t)
        i = int(np.searchsorted(times, t, side="right"))-1
        if t in kept:
            result.append(kept[t])
            continue
        left = int(times[i]) if i >= 0 else None
        right = int(times[i+1]) if i+1 < len(times) else None
        if left is None:
            value, kind, age = float(values[0]), "backfill_first", int(times[0])-t
        elif right is not None and right-left <= max_bridge:
            value = kept[left]+(kept[right]-kept[left])*(t-left)/(right-left)
            kind, age = "linear_bridge", t-left
        else:
            value, kind, age = kept[left], "carry_forward", t-left
        result.append(value)
        filled.append({"utc": t, "reason": decisions[t]["hard_check"] if t in decisions and decisions[t]["hard_check"] != "range_pass"
                       else "spike_rejected" if t in decisions else "absent_native_slot", "method": kind,
                       "left_observation": left, "right_observation": right, "age_s": age, "value": value})
    # HEC-DSS stores single-precision regular values; keep that precision equal.
    result = np.asarray(result, dtype=np.float32).astype(float)
    return stamps, result, {"cadence_s": cadence, "mode": mode, "threshold_uScm": threshold,
        "native_slots": len(stamps), "raw_rows": len(rows), "hard_valid_rows": len(valid), "retained_rows": len(kept),
        "rows": list(decisions.values()), "filled_slots": filled,
        "max_fill_age_s": max((r["age_s"] for r in filled), default=0)}


def held_on_steps(stamps, values, times):
    if len(stamps) != len(values) or not np.isfinite(values).all() or (np.diff(stamps) <= 0).any():
        raise ValueError("invalid prepared source")
    if times[0] < stamps[0] or times[-1] > stamps[-1]:
        raise ValueError("model interval exceeds frozen primary support")
    index = np.searchsorted(stamps, times, side="right")-1
    return np.asarray(values)[index]


def replace_after_origin(source, node, values, issue):
    if node not in source.boundary or len(values) != len(source.boundary[node]) or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("invalid Martinez replacement")
    result = copy.deepcopy(source)
    result.boundary[node][issue+1:] = values[issue+1:]
    return result


def stage_exchange(water, grid, node):
    """Independent stage-water continuity, including every attached port."""
    net = grid.net
    demand = water.flow[:, np.asarray(net.up) == node, 0].sum(axis=1)
    demand -= water.flow[:, np.asarray(net.down) == node, 1].sum(axis=1)
    demand += water.opening_flow[:, np.asarray(net.open_node) == node].sum(axis=1)
    attached = (~grid.qext_pool) & (grid.qext_at == node)
    demand -= water.qext[:, attached].sum(axis=1)
    for basin, flow in zip(net.basins, water.basin_flow):
        demand += flow[:, len(basin.face_a):][:, np.asarray(basin.bank_node) == node].sum(axis=1)
    return np.maximum(demand, 0.), np.maximum(-demand, 0.)
