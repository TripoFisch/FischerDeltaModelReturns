"""Check whether a structural shortage was created by the diagnostic clock."""

import json
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import anchor
import numpy as np
import predict as p
import replay

ORIGINAL = p.predict
SPLITS = ("fixed", "clock", "count")


def timed(past, features, delay, split, reference):
    if split not in SPLITS or reference not in ("median", "hold"):
        raise ValueError("Unknown experiment")
    if len(past) != 100 or len(features) <= 100 or delay not in (0, 8, 24):
        raise ValueError("Invalid support")
    kept = np.flatnonzero(np.isfinite(past[: 100 - delay]))
    if not len(kept):
        raise ValueError("No earlier reading")
    value = np.median(past[kept]) if reference == "median" else past[kept[-1]]
    flat = np.full(len(features) - 100, value)
    if split == "fixed":
        x, reason = ORIGINAL(past, features, delay)
        return (x if reason == "active" else flat), reason
    if split == "count":
        midpoint = len(kept) // 2
        halves = (kept[:midpoint], kept[midpoint:])
    else:
        midpoint = (100 - delay) // 2
        halves = (kept[kept < midpoint], kept[kept >= midpoint])
    if min(map(len, halves)) < 32:
        return flat, "history"
    try:
        for train, test in (halves, halves[::-1]):
            x = p.estimate(features, past, train, test)
            a = x - past[test]
            b = np.median(past[train]) - past[test]
            if not (abs(a).mean() < abs(b).mean() and a @ a < b @ b):
                return flat, "cross_validation"
        return p.estimate(features, past, kept, slice(100, None)), "active"
    except ValueError as exc:
        return flat, str(exc)


def summarize(result):
    data = result["sites"]
    out = {
        "guards": result["guards"],
        "scores": {k: v["all"] for k, v in result["scores"].items()},
    }
    active = {}
    for mode in p.HYPOTHESES:
        names = [
            key
            for key, row in data.items()
            if row.get("choice", {}).get(mode) == "active"
        ]
        active[mode] = {
            "names": names,
            "scores": {
                k: anchor.weights(
                    (s.rsplit("-", 1)[1], data[s]["scores"][k]["all"]) for s in names
                )
                for k in ("hold", "median", mode)
            },
        }
    out["active"] = active
    return out


def run(water, model, archive):
    flow = {d: p.predictors(water, d) for d in replay.DATES}
    cases = list(anchor.evidence(model, archive))
    base = json.loads((Path(__file__).resolve().parent / "results.json").read_bytes())
    data = {}
    for delay in (0, 8, 24):
        for q in (None, 25, 50, 75):
            key = f"lag_{delay // 4}_optical_{q}"
            methods = data[key] = {}
            for split in SPLITS:
                for ref in ("median", "hold"):
                    func = partial(timed, split=split, reference=ref)
                    with patch.object(p, "predict", func):
                        row = p.evaluate(cases, flow, delay, q)
                    if split == "fixed" and ref == "median" and row != base[key]:
                        raise ValueError("Control changed")
                    methods[split + "_" + ref] = (
                        summarize(row)
                        if q is None
                        else {
                            "guards": row["guards"],
                            "scores": {k: v["all"] for k, v in row["scores"].items()},
                        }
                    )
                a, b = (methods[split + "_" + k] for k in ("median", "hold"))
                if a.get("active") != b.get("active") or any(
                    a["guards"][m]["fits"] != b["guards"][m]["fits"]
                    for m in p.HYPOTHESES
                ):
                    raise ValueError("Forecast depended on fallback")
    return data


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for h in (0, 2, 6):
        for method, row in data[f"lag_{h}_optical_None"].items():
            print(
                h,
                method,
                [
                    (
                        m,
                        row["guards"][m]["fits"],
                        round(row["scores"][m]["mae"], 4),
                        round(row["scores"][m]["rmse"], 4),
                    )
                    for m in p.HYPOTHESES
                ],
            )
