"""Separate archived level and total discharge checks. No invented split data."""

import sys
from pathlib import Path

import numpy as np
from development import BANK, OLD, save
from overflow import discharge, fit, invert, trend
from paired import combined


def assess(cache, out):
    rows = combined(cache)
    pairs = [r for r in rows.values() if r["components"] == 2]
    h, q = np.array([[r["level"], r["flow"]] for r in pairs]).T
    laws = fit(rows)["laws"]
    single = {"affine": trend(h, q, 1.0), "manning": trend(h, q, 5 / 3)}
    records = {}
    for i, s in OLD.items():
        height = s["level"]
        flow = s["flow"]
        station = flow - s["channel_discrepancy"]
        wide = s["width"] >= BANK["threshold"]
        predictions = {}
        for name, law in single.items():
            a, b, p = law
            predictions[name] = {
                "stage": [(v ** (1 / p) - b) / a for v in (flow, station)],
                "discharge": [discharge(height + d, law) for d in (0.0, -0.1, 0.1)],
            }
        for name in ("crest", "open"):
            main = laws["main"]
            extra = laws[name]
            mapped = [invert(v, main, extra) for v in (flow, station)]
            predictions[name] = {
                "stage": [v[2] for v in mapped],
                "discharge": [
                    discharge(height + d, main) + discharge(height + d, extra)
                    for d in (0.0, -0.1, 0.1)
                ],
                "active": [v[1] > 1.0e-7 for v in mapped],
                "over_at_level": [
                    discharge(height + d, extra) > 1.0e-7 for d in (0.0, -0.1, 0.1)
                ],
            }
        records[i] = {
            "level": height,
            "channel": flow,
            "station": station,
            "broad": wide,
            "inside": bool(q.min() <= flow <= q.max()),
            "estimates": predictions,
        }
    groups = {}
    for key, eligible in [
        ("all", lambda x: True),
        ("high", lambda x: x["channel"] > 300),
        ("inside", lambda x: x["inside"]),
    ]:
        subset = [r for r in records.values() if eligible(r)]
        if not subset:
            continue
        scores = {}
        for k in subset[0]["estimates"]:
            stages = [
                np.abs(np.array(x["estimates"][k]["stage"]) - x["level"])
                for x in subset
            ]
            flow_errors = [
                np.abs(np.array(x["estimates"][k]["discharge"]) - x["channel"])
                for x in subset
            ]
            z = {
                "stage_mae": np.mean(stages, axis=0).tolist(),
                "flow_mae": np.mean(flow_errors, axis=0).tolist(),
            }
            if k in ("crest", "open"):
                z["flow_wrong"] = np.sum(
                    [
                        np.array(x["estimates"][k]["active"]) != x["broad"]
                        for x in subset
                    ],
                    axis=0,
                ).tolist()
                z["level_wrong"] = np.sum(
                    [
                        np.array(x["estimates"][k]["over_at_level"]) != x["broad"]
                        for x in subset
                    ],
                    axis=0,
                ).tolist()
            scores[k] = z
        groups[key] = {"n": len(subset), "results": scores}
    save(
        out,
        "waterline.json",
        {"single": single, "parallel": laws, "records": records, "scores": groups},
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assess(Path(sys.argv[1]), Path(sys.argv[2]))
