"""Summarize independent widths, forced footprint budgets and station-level gains and losses."""

import json
import sys
from pathlib import Path

import numpy as np
from forms import LEGACY
from grade import evaluate_date, summary
from replay import DATES
from routes import ROUTES
from width import MODES, VOLUME

CASES = MODES + ROUTES


def account(data):
    cross = {}
    for n, rows in data["crossings"].items():
        block = cross[n] = {}
        table = data["tables"][n]
        for level in ("zero", "low", "mid", "high"):
            h = [row["elevations"][level] for row in table]
            part = block[level] = {"stage_m": float(np.mean([s["level_m"] for s in h]))}
            for kind in ("mapped", "terrain"):
                values = [v[level][kind] for v in rows]
                part[kind] = {
                    "count": len(h),
                    "dry": [
                        i + 1 for i, r in enumerate(values) if r.get("axis_dry", True)
                    ],
                    "open": [
                        i + 1 for i, r in enumerate(values) if r.get("censored", False)
                    ],
                    "narrow": [
                        i + 1
                        for i, (r, t) in enumerate(zip(values, h, strict=True))
                        if r.get("span_m", 0) < t["top_m"]
                    ],
                    "constrained": [
                        i + 1
                        for i, (r, t) in enumerate(zip(values, h, strict=True))
                        if not r.get("censored", False)
                        and not r.get("axis_dry", True)
                        and 0.9 * t["top_m"] <= r.get("span_m", 0) <= 1.1 * t["top_m"]
                    ],
                }
    out = {}
    for mode, row in data["allocation"].items():
        rec = out[mode] = {
            "pool_volume_ratio": row["volume_m3"] / VOLUME,
            "channel": {},
            "sound_overlap_m2": row["near_soundings_m2"],
        }
        for n, vals in row["channels"].items():
            area = sum(r["taken_m2"] for r in vals)
            volume = sum(r["taken_m3"] for r in vals)
            rec["channel"][n] = {
                "area_ratio": area / sum(r["target_m2"] for r in vals),
                "volume_ratio": volume / sum(r["target_m3"] for r in vals),
                "outside_axis_m2": sum(r["outside_centered_m2"] for r in vals),
            }
        rec["arithmetic"] = bool(
            not row["touches_frame"]
            and abs(rec["pool_volume_ratio"] - 1.0) <= 0.10
            and all(
                r["area_ratio"] >= 0.9 and abs(r["volume_ratio"] - 1.0) <= 0.10
                for r in rec["channel"].values()
            )
        )
    return {"widths": cross, "accounting": out}


def compare_all(runs, observations, out):
    previous = json.loads(LEGACY.read_bytes())
    data = {d: evaluate_date(d, runs, observations, CASES) for d in DATES}
    controls = {}
    for day, row in data.items():
        ctrl = json.loads((runs / "control" / (day + "-7.json")).read_bytes())
        assert ctrl == previous[day]["runs"]["7"]
        controls[day] = ctrl["channel_hash"]
    metrics = summary(data, CASES)
    for mode in CASES:
        change = {}
        for d, r in data.items():
            for site, record in r["sites"].items():
                a = record["scores"]["original"]["error"]["all"]
                b = record["scores"][mode]["error"]["all"]
                if a["n"] != b["n"]:
                    raise ValueError("Unpaired comparison")
                if a["n"]:
                    change[d + " " + site] = {
                        k: 100.0 * (b[k] / a[k] - 1.0) for k in ("mae", "rmse")
                    }
        row = metrics[mode]
        row["changes_percent"] = change
        row["stations_better_both"] = sum(
            bool(max(r.values()) < 0.0) for r in change.values()
        )
        row["stations_worse_both"] = sum(
            bool(min(r.values()) > 0.0) for r in change.values()
        )
        h = [
            r["sites"]["HOL"]["scores"][mode]["error"]["all"]["rmse"]
            for r in data.values()
        ]
        print(
            mode,
            "Holland",
            np.round(h, 4),
            "five",
            row["errors"]["all"]["mae"],
            row["errors"]["all"]["rmse"],
            "both",
            row["stations_better_both"],
            row["stations_worse_both"],
            "losses",
            row["losses"],
            row["passes_errors"],
        )
        print(
            "max loss", max((q, k, m) for k, r in change.items() for m, q in r.items())
        )
    (out / "summary.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n"
    )
    (out / "results.json").write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    )
    print("exact controls", controls)


def geometry(out):
    result = {}
    for kind in ("geometry", *ROUTES):
        doc = json.loads((out / (kind + ".json")).read_bytes())
        result[kind] = account(doc)
        for n, row in result[kind]["widths"].items():
            w = row["zero"]["mapped"]
            print(kind, n, w)
        for k, v in result[kind]["accounting"].items():
            print(
                kind,
                k,
                round(v["pool_volume_ratio"], 4),
                [
                    (n, round(c["area_ratio"], 4), round(c["volume_ratio"], 4))
                    for n, c in v["channel"].items()
                ],
                v["arithmetic"],
            )
    (out / "support.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        geometry(Path(sys.argv[1]))
    else:
        compare_all(*map(Path, sys.argv[1:4]))
