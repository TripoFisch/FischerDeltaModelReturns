"""Test whether the issued hydrograph remains in the same regime throughout."""

import numpy as np
from flow_memory import means
from regime import source

RULES = ("range", "envelope", "double")
NAMES = tuple(f"{rule}_{kind}" for rule in RULES for kind in ("steady", "memory"))


def flags(h, q, records, sign):
    signal = source(h, q, records, sign)
    if signal is None or not np.all(signal[0]):
        return None
    flow = sign * means(h, q)
    past = [z[0] for z in records.values()]
    return {
        "range": bool(np.max(signal[2]) < 1.0),
        "envelope": bool(np.min(flow) >= min(past) and np.max(flow) <= max(past)),
        "double": bool(np.max(flow) < 2 * flow[0] and np.min(flow) > 0.5 * flow[0]),
    }


def apply(f, guard):
    for name in NAMES:
        rule, kind = name.split("_")
        f[name] = f[kind] if guard and guard[rule] else f["lasting"]
