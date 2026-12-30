"""Prior-only switches applied to the same pair of pre-existing forecasts."""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from frontier import panels
from phase_projection import WIDTHS, group, predict
from receipts import save
from rolling_flow import grade, pooled, verify
from warning_clock import LATENCIES
from wave_gate import METHODS, prior_gates

BASE = (
    Path(__file__).resolve().parents[1] / "budget216_rolling_20261230" / "results.json"
)


def switched(fc, gates):
    """Preserve the previous comparison harness. Translate the public labels on export."""
    hold = fc.path["raw"]
    branch = fc.path["tide"]
    path = {"raw": hold}
    for old, new in METHODS.items():
        path[old] = np.where(gates[new][:, None], branch, hold)
    return replace(fc, path=path)


def named(obj):
    if isinstance(obj, dict):
        return {
            METHODS.get(k, k): named(v)
            for k, v in obj.items()
            if k not in ("rare", "repeated")
        }
    return obj


def study(path):
    base = json.loads(BASE.read_bytes())["results"]
    feed = list(panels(path))
    results = {}
    for c, delay in LATENCIES.items():
        groups = {}
        sites = {}
        dates = {}
        applied = {}
        for p in feed:
            fc = predict(p, delay)
            gates = prior_gates(p, fc.d.front)
            a = applied.setdefault(p.site, dict.fromkeys(gates, 0))
            for label, mask in gates.items():
                a[label] += int(mask.sum())
            trial = switched(fc, gates)
            row = {str(h): verify(p, trial, h) for h in WIDTHS}
            groups.setdefault(group(p), []).append(row)
            dates.setdefault(group(p), {}).setdefault(p.day, []).append(row)
            sites.setdefault(p.site, []).append(row)
        stations = {u: pooled(v) for u, v in sites.items()}
        for u, item in stations.items():
            for h, w in item.items():
                prior = base[c]["station"][u][h]
                if w["samples"] != prior["samples"] or any(
                    not np.isclose(w["raw"][k], prior["raw"][k], rtol=1e-8)
                    for k in ("ss", "absolute")
                ):
                    raise ValueError("Changed reference forecast")
        results[c] = {
            "group": {g: pooled(v) for g, v in groups.items()},
            "station": stations,
            "switch_count": applied,
            "by_start": {
                g: {d: pooled(v) for d, v in by.items()} for g, by in dates.items()
            },
        }
    return named({"results": results, "gates": grade(results)})


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for name, data in obj["results"].items():
        for h, r in data["group"]["freeport"].items():
            print(
                name,
                h,
                r["decisions"],
                [
                    (
                        k,
                        round(r[k]["rmse"], 3),
                        round(r[k]["mae"], 3),
                        r[k]["wins"],
                        r[k]["losses"],
                    )
                    for k in ("raw", *METHODS.values())
                ],
            )
        for k in METHODS.values():
            print(k, [(s, by[k]) for s, by in data["switch_count"].items() if by[k]])
    for k, y in obj["gates"].items():
        print(
            k,
            y["wide"],
            [
                (h, z["freeport"], len(z["fails"]), z["starts"])
                for h, z in y["leads"].items()
            ],
        )
