"""Data-supported initialization of a mixed lagoon between monitored reaches."""

import numpy as np

from seed import tidal_mean


def envelope(current, meters, strict=True):
    """Nearest edge of the measured range, with optional bias corroboration."""
    if not np.isfinite(current) or current < 0 or len(meters) < 3:
        raise ValueError("invalid pool or surrounding sites")
    if any(m is None for m in meters):
        return current
    a = np.array(meters)
    if (
        not np.isfinite(a).all()
        or a.shape != (len(meters), 2)
        or a[:, 0].min() <= 0
        or a[:, 1].min() < 0
    ):
        raise ValueError("invalid pre-issue means")
    edge = float(np.clip(current, a[:, 0].min(), a[:, 0].max()))
    if strict and np.any((edge - current) * (a[:, 0] - a[:, 1]) <= 0):
        return current
    return edge


def estimate(times, y, model):
    ok = np.isfinite(y) & (y > 0)
    mean = tidal_mean(times, y, times[-1])
    if mean is None:
        return None
    bins = (times[-1] - times) // 3600
    h = np.unique(bins[ok & (bins < 25)])
    return [mean, float(np.mean([model[(bins == b) & ok].mean() for b in h]))]


def apply(st, mode):
    _, _, g, issue, _, tr, clock, given, held, prior, past = st
    pool = g.pool_names.index("franks_tract")
    times = clock[issue - 300 : issue + 1]
    assert len(times) == len(past) == len(prior) == 301
    meters = {}
    for name in [
        "Dutch Slough at Jersey Island",
        "False River near Oakley",
        "Holland Cut near Bethel Island",
    ]:
        j = next(j for j, s in enumerate(given) if s[0] == name)
        assert given[j] not in held
        meters[name] = estimate(times, past[:, j], prior[:, given[j][1]])
    c = float(tr.cp[pool])
    edge = envelope(c, list(meters.values()), mode == "bounded")
    m = tr.mass()
    tr.cp[pool] = edge
    extra = tr.mass() - m
    tr.added += extra
    return {"meters": meters, "original": c, "updated": edge, "added": extra}
