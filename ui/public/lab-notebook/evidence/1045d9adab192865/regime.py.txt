"""Site-independent flow-regime weighting in a connected freshwater corridor."""

from itertools import pairwise

import numpy as np
from flow_memory import estimate, means

NAMES = ("steady", "main", "local", "span", "memory")


def verify_path(geom):
    reaches = {e["id"]: e for e in geom["elements"]}
    path = [*range(414, 423), 366]
    for a, b in pairwise(path):
        if reaches[a]["down"] != reaches[b]["up"]:
            raise ValueError("not a connected river path")
    if reaches[421]["down"] != reaches[365]["up"]:
        raise ValueError("gate junction changed")
    return path


def source(h, q, records, sign):
    flow = sign * means(h, q)
    valid = (flow > 1e-6) & (2 * flow >= means(h, q, True))
    if not (records and valid[0]):
        return None
    logs = np.log([x for x, _ in records.values()])
    low, high = np.quantile(logs, [0.1, 0.9])
    delta = np.log(np.where(valid, flow / flow[0], 1.0))
    span = high - low
    share = 1.0 - np.exp(-np.abs(delta))
    normal = (
        np.clip(np.abs(delta) / span, 0, 1) if span > 1.0e-6 else np.ones_like(delta)
    )
    return (
        valid,
        share,
        normal,
        delta,
        estimate(records, 0),
        np.ptp([x for _, x in records.values()]),
    )


def carry(h, values):
    # Exact response of a 25-hour linear reservoir with a piecewise constant
    # input represented by each interval's average of its two end samples.
    out = np.zeros(len(h))
    for i in range(1, len(h)):
        a = -np.expm1(-(h[i] - h[i - 1]) / 25.0)
        out[i] = out[i - 1] + a * ((values[i] + values[i - 1]) / 2 - out[i - 1])
    return out


def adjust(h, delay, baseline, common, branch):
    if common is None:
        return dict.fromkeys(NAMES, baseline), {}
    valid, share, normal, delta, slope, bound = common
    local, part = branch[:2] if branch else (valid, share)
    slow = means(h, baseline)
    drift = slow - slow[0]
    weight = np.clip((h - delay - 24) / 25, 0.0, 1.0)
    empirical = (
        carry(h, np.clip(slope * delta, -bound, bound))
        if slope is not None
        else np.zeros(len(h))
    )
    shifts = {
        "steady": np.zeros(len(h)),
        "main": drift * share,
        "local": drift * part,
        "span": drift * normal,
        "memory": drift * normal + (1.0 - normal) * empirical,
    }
    curves = {}
    for name, motion in shifts.items():
        live = valid & local if name == "local" else valid
        result = np.maximum(
            0.0, baseline + np.where(live, weight * (motion - drift), 0.0)
        )
        assert (
            np.array_equal(result[weight == 0], baseline[weight == 0])
            and np.isfinite(result).all()
        )
        curves[name] = result
    return curves, {
        "replacement_end": float(share[-1]),
        "span_end": float(normal[-1]),
        "empirical_end": float(empirical[-1]),
        "support": int(np.sum(valid & (weight > 0))),
    }
