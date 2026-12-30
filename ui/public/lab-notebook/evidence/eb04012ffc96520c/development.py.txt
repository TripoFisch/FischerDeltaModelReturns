"""Public channels, quality labels and paired comparisons at one time."""

import json
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import benches
import numpy as np
import ramp
from discharge import rows, urls
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement
from fetch import digest
from score import save
from sections import FT

D = Path(__file__).resolve().parent
PRIOR = D.parent / "delta_flood_boundary_20261230"
SOURCE = Path("python/fdmr_plugins/river_routing/channel.py")
OLD = json.loads((PRIOR / "sections.json").read_bytes())["records"]
assert (
    len(OLD) == 10
    and digest(PRIOR / "sections.json")
    == json.loads((PRIOR / "verified.json").read_bytes())["sha256"]["sections.json"]
)


def event(r):
    return r["field_visit_id"], r["time"]


def epoch(t):
    return int(datetime.fromisoformat(t).timestamp())


def observed(root):
    g, h, p = [rows(root, k) for k in ("flow", "height", "sections")]
    groups = defaultdict(list)
    for r in p:
        assert [
            r["channel_" + k + "_unit"] for k in ("flow", "width", "area", "velocity")
        ] == ["ft^3/s", "ft", "ft^2", "ft/s"]
        groups[event(r)].append(r)
    flows = {event(v): v for v in g}
    heights = {event(v): v for v in h}
    assert len(flows) == len(g) and len(heights) == len(h)
    assert groups.keys() == flows.keys() == heights.keys()
    records = {}
    for key, components in sorted(groups.items(), key=lambda kv: kv[0][1]):
        _visit, t = key
        x = components[0]
        number = x["measurement_number"]
        assert number not in records and all(
            v["measurement_number"] == number for v in components
        )
        flow = flows[key]
        gauge = heights[key]
        assert flow["unit_of_measure"] == "ft^3/s" and gauge["unit_of_measure"] == "ft"
        assert flow["approval_status"] == gauge["approval_status"] == "Approved"
        record = {
            "time": t,
            "station": float(flow["value"]) * FT**3,
            "level": float(gauge["value"]) * FT
            if gauge["value"] not in ("", None)
            else None,
            "datum": gauge["vertical_datum"],
            "rating": flow["measurement_rated"],
            "control": flow["control_condition"],
            "components": len(components),
        }
        if len(components) == 1:
            q, w, a, u = [
                float(x["channel_" + k]) * FT**n
                for k, n in zip(
                    ("flow", "width", "area", "velocity"), [3, 1, 2, 1], strict=True
                )
            ]
            record.update(
                flow=q,
                width=w,
                area=a,
                velocity=u,
                channel_discrepancy=q - record["station"],
                area_velocity_discrepancy_pct=(a * u / q - 1) * 100,
                distance=x["channel_location_distance"],
                unit=x["channel_location_distance_unit"],
                direction=x["channel_location_direction"],
                equipment=x["measurement_type"],
            )
            record["status"] = "test" if min(q, w, a, u) > 0 else "nonpositive"
        else:
            record["status"] = "multiple"
        records[number] = record
    return records


def shape(data):
    result = channel.fit(
        [
            ChannelMeasurement(0, r["flow"], r["area"], r["width"], r["velocity"])
            for r in data
        ]
    )
    assert result is not None
    return result


def partition(train):
    a = sorted(train, key=lambda r: r["width"])
    w = np.array([r["width"] for r in a])
    cut = int(np.argmax(np.diff(np.log(w)))) + 1
    lo, hi = a[:cut], a[cut:]
    left = max(lo, key=lambda r: r["flow"])
    right = min(hi, key=lambda r: r["flow"])
    return {
        "threshold": float(math.sqrt(w[cut - 1] * w[cut])),
        "narrow": float(np.median(w[:cut])),
        "broad": float(np.median(w[cut:])),
        "start": left["flow"],
        "end": right["flow"],
        "lower": left["width"],
        "upper": right["width"],
    }


BANK = partition(list(OLD.values()))


def smooth(q, params):
    z = (math.log(q) - math.log(params["start"])) / math.log(
        params["end"] / params["start"]
    )
    f = min(max(z, 0.0), 1.0)
    return f * f * (3 - 2 * f)


def current(model, q):
    return [float(model.width(q)), float(model.area(q)), float(model.velocity(q))]


def compute(records):
    train = list(OLD.values())
    baseline = shape(train)
    a = benches.fit(train)
    b = ramp.parameters(train)
    rows = {}
    for i, r in records.items():
        if r["status"] != "test":
            continue
        q = r["flow"]
        other, extra = ramp.predict(b, train, q)
        vals = {**benches.predict(a, q), **other, "current": current(baseline, q)}
        w, area, v = other["piecewise"]
        s = smooth(q, BANK)
        vals["transition"] = [(1 - s) * BANK["narrow"] + s * BANK["broad"], area, v]
        x = (
            (1 - s) * BANK["lower"] + s * BANK["upper"]
            if BANK["start"] <= q <= BANK["end"]
            else w
        )
        vals["endpoints"] = [x, area, v]
        rows[i] = {"predictions": vals, "extrapolated": extra}
    return rows, baseline


def score(records, predictions, keys, threshold=BANK["threshold"]):
    if not keys:
        return {"n": 0}
    truth = np.array(
        [[records[i][k] for k in ("width", "area", "velocity")] for i in keys]
    )
    observed = truth[:, 0] >= threshold
    result = {}
    for key in predictions[keys[0]]["predictions"]:
        vals = np.array([predictions[i]["predictions"][key] for i in keys])
        broad = vals[:, 0] >= threshold
        assert np.min(vals) > 0
        assert np.allclose(vals[:, 1] * vals[:, 2], [records[i]["flow"] for i in keys])
        result[key] = {
            "absolute": np.mean(abs(vals - truth), axis=0).tolist(),
            "log": np.mean(abs(np.log(vals / truth)), axis=0).tolist(),
            "false": int(sum(broad & ~observed)),
            "missed": int(sum(observed & ~broad)),
        }
    return {
        "n": len(keys),
        "broad": int(observed.sum()),
        "keys": keys,
        "metrics": result,
    }


def subsets(records, preds):
    masks = {
        "all": lambda r: True,
        "closure": benches.checked,
        "reliable": lambda r: r["rating"] in ("Good", "Fair"),
        "good": lambda r: r["rating"] == "Good",
        "fair": lambda r: r["rating"] == "Fair",
        "poor": lambda r: r["rating"] == "Poor",
        "position": lambda r: (
            r["distance"] == "300.00"
            and r["unit"] == "ft"
            and r["direction"] == "Downstream"
        ),
        "range": lambda r: (
            min(x["flow"] for x in OLD.values())
            <= r["flow"]
            <= max(x["flow"] for x in OLD.values())
        ),
    }
    return {
        k: score(records, preds, [i for i in preds if f(records[i])])
        for k, f in masks.items()
    }


def run(cache, out):
    records = observed(cache)
    preds, fit = compute(records)
    save(
        out,
        "inputs.json",
        {
            "prior": digest(PRIOR / "sections.json"),
            "fitter": digest(SOURCE),
            "sources": {
                k: {"url": url, "sha256": digest(cache / (k + ".json"))}
                for k, url in urls().items()
            },
            "records": records,
        },
    )
    save(
        out,
        "onset.json",
        {
            "split": BANK,
            "current_break": fit.q_break,
            "predictions": preds,
            "scores": subsets(records, preds),
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
