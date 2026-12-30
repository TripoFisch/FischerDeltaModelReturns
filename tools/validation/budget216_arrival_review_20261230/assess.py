"""Read-only audit. The earlier trial and station readings are never executed or opened as a database."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "budget216_arrival_20261230"
REG = ROOT.parents[1] / "docs/lab-notebook/entries/budget216-arrival-20261230.json"
CORE = ("colusa", "marysville", "ripon", "stevinson")
EXTRA = ("freeport", "whole_san_joaquin")
METHODS = ("hold", "route", "add", "ratio", "anchor")


def close_volume(v):
    q = v["input"] + v["gain"] - v["loss"] - v["storage_change"] - v["delivered"]
    scale = max(
        1.0,
        sum(
            abs(v[k]) for k in ("input", "gain", "loss", "storage_change", "delivered")
        ),
    )
    if abs(q) / scale > 1.0e-9 or not 0 <= v["error"] <= 1.0e-9:
        raise ArithmeticError("Unaccounted movement")
    return abs(q) / scale


def pooled(rows, metric):
    n = sum(v["n"] for v in rows)
    return math.sqrt(math.fsum(v["n"] * v[metric] ** 2 for v in rows if v["n"]) / n)


def gate(results):
    return (
        all(
            row["primary_gain_pct"] >= 1
            and row["transfer_gain_pct"] >= 0
            and row["primary_improved"] >= 3
            for row in results.values()
        )
        and results["full"]["worst_primary_relative"] <= 1.05
    )


def inspect(inputs):
    data = inputs["rows"]
    if len(data) != 15 or any(len(d) != 7 for d in data.values()):
        raise ValueError("Unrecognized case list")
    cases = [entry for site in data.values() for entry in site.values()]
    if any(set(e) != set(METHODS) for e in cases):
        raise ValueError("A case is absent")
    max_close = 0.0
    for case in cases:
        support = case["hold"]["daily_n"]
        for v in case.values():
            if (
                len(support) != 14
                or v["daily_n"] != support
                or sum(support) != v["full"]["n"]
            ):
                raise ValueError("Invalid daily support")
            if v["first"]["n"] != support[0]:
                raise ValueError("First day support mismatch")
            max_close = max(max_close, close_volume(v["balance_Mm3"]))
    control = [k for k in data if k not in CORE + EXTRA]
    if len(control) != 9:
        raise ValueError("Wrong transfer sites")
    rows = {}
    for m in METHODS:
        scores = {}
        for span in ("first", "full"):

            def rms(k, metric, candidate, period=span):
                return pooled([v[candidate][period] for v in data[k].values()], metric)

            rel = {k: rms(k, "rmse", m) / rms(k, "rmse", "hold") for k in data}
            gains = {}
            for title, group in (("primary", CORE), ("transfer", control)):
                rates = {
                    c: math.fsum(
                        rms(k, "rmse", c) / rms(k, "rms_obs", c) for k in group
                    )
                    for c in ("hold", m)
                }
                value = 100 * (1 - rates[m] / rates["hold"])
                if abs(value - inputs["groups"][title][span]["gain_pct"][m]) > 1.0e-8:
                    raise ArithmeticError("Group score discrepancy")
                gains[title + "_gain_pct"] = value
            scores[span] = {
                **gains,
                "primary_improved": sum(rel[k] < 1 for k in CORE),
                "worst_primary_relative": max(rel[k] for k in CORE),
                "relative_rmse": rel,
            }
        rows[m] = {"pass": gate(scores), "metrics": scores}
    return {
        "cases": len(cases),
        "target_hours": sum(v["hold"]["full"]["n"] for v in cases),
        "max_volume_relative_error": max_close,
        "point_closure": max(
            v["balance_Mm3"]["error"] for e in cases for v in e.values()
        ),
        "rules": rows,
    }


def assess():
    files = [REG] + [
        ORIGINAL / n
        for n in (
            "arrival_cases.py",
            "controls.py",
            "protocol.md",
            "check_controls.py",
            "results.json",
        )
    ]
    report = inspect(json.loads(files[-1].read_bytes()))
    report["input_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files
    }
    return report


if __name__ == "__main__":
    result = assess()
    with Path(sys.argv[1]).open("x") as f:
        f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(
        result["cases"],
        result["target_hours"],
        result["max_volume_relative_error"],
        result["point_closure"],
    )
    for k, d in result["rules"].items():
        print(
            k,
            d["pass"],
            *(round(r["worst_primary_relative"], 4) for r in d["metrics"].values()),
        )
