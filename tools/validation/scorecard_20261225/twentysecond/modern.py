"""Run the previous paired design on new seasonal data as well as the old checks."""

from copy import deepcopy
import json
from pathlib import Path
import sys

import extra
import fetch
import replay as r
from channel import targets, shape, area_checks


def evaluate(inputs, target, width, built=None):
    kept = {}
    detail = {}
    for k, x in inputs.items():
        pairs, info = r.run(x, deepcopy(built) if built else shape(target, width), True)
        if pairs:
            kept[k] = pairs
            info["scores"] = r.readout(pairs)
        detail[k] = info
    return {"pooled": r.pool(kept), "windows": detail}


def run(previous, folder, archive):
    target = targets(previous)
    new = {str(d): r.season(folder, str(d)) for d in extra.BLOCKS}
    old = {str(d): r.season(previous, str(d)) for d in fetch.BLOCKS if d.year >= 2025}
    december = {
        d: r.december(archive, d) for d in ("2026-12-05", "2026-12-12", "2026-12-19")
    }
    x = december["2026-12-12"]
    full = {"continuous": (*x[:3], r.stamp("2026-12-05"), x[4], r.stamp("2026-12-26"))}
    out = {"anchor": target[r.WAX]}
    for group, data in (
        ("new", new),
        ("old", old),
        ("weekly", december),
        ("continuous", full),
    ):
        out[group] = {}
        for label, fit, w in (("control", None, 0), ("candidate", target, 550)):
            report = evaluate(data, fit, w)
            out[group][label] = report
            print(
                group,
                label,
                [round(s["rmse"], 3) for s in report["pooled"].values()],
                report["pooled"]["share_pp"],
                flush=True,
            )
    out["area"] = {
        k: area_checks(previous, shape(f, 0))
        for k, f in [("control", None), ("candidate", target)]
    }
    return out


if __name__ == "__main__":
    previous, folder, archive, outfile = map(Path, sys.argv[1:])
    result = run(previous, folder, archive)
    outfile.write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )
