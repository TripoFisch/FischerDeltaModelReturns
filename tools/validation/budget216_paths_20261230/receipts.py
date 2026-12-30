"""Common-support receipt. Round after scoring and preserve conservation residuals."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from arrival_cases import SLICES


def small(v):
    if isinstance(v, dict):
        return {k: small(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [small(x) for x in v]
    if isinstance(v, np.generic):
        return small(v.item())
    if isinstance(v, float):
        return float(format(v, ".10g"))
    return v


def compress(data):
    """Daily RMSE in m3/s. Water is in million cubic metres."""
    out = {k: v for k, v in data.items() if k != "rows"}
    out["rmse_order"] = list(SLICES)
    out["volume_order"] = [
        "input",
        "storage_change",
        "gain",
        "loss",
        "delivered",
        "floor",
        "error",
    ]
    out["rows"] = {}
    worst = 0.0
    for k, rows in data["rows"].items():
        out["rows"][k] = {}
        for d, values in rows.items():
            if "missing" in values:
                out["rows"][k][d] = values
                continue
            record = {"daily_n": values["hold"]["daily_n"], "methods": {}}
            for name, item in values.items():
                balance = item["balance_Mm3"]
                worst = max(worst, balance["error"])
                v = {
                    "rmse": [item[p].get("rmse") for p in SLICES],
                    "daily": item["daily_rmse"],
                    "volume": [balance[m] for m in out["volume_order"]],
                }
                if "details" in balance:
                    v["details"] = balance["details"]
                record["methods"][name] = v
            out["rows"][k][d] = record
    out["maximum_relative_closure_error"] = worst
    return small(out)


def save(out, path):
    with Path(path).open("x") as f:
        f.write(json.dumps(small(out), allow_nan=False, separators=(",", ":")) + "\n")


def short(data):
    print(
        "age",
        data["age"],
        "missing",
        data["skipped"],
        "closure",
        data["maximum_relative_closure_error"],
    )
    for group in ("primary", "transfer", "separate"):
        for span in ("six", "first", "late", "full"):
            if span not in data["groups"][group]:
                continue
            g = data["groups"][group][span]
            print(
                group,
                span,
                " ".join(
                    f"{k} {v:.2f}/{g['sites_ahead'][k]}"
                    for k, v in g["gain_pct"].items()
                    if k != "hold" and v is not None
                ),
            )
    for site in ("colusa", "ripon", "marysville", "stevinson", "modesto", "vernalis"):
        scores = data["stats"][site]
        if scores["starts"]:
            print(
                site,
                scores["starts"],
                *(
                    [round(v["rmse"], 4) for v in scores["slices"][s].values()]
                    for s in ("first", "full")
                ),
            )
