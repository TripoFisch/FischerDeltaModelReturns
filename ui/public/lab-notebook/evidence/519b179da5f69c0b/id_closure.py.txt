"""A rounding and bounded-uncertainty audit in the source's reported units."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from itertools import product

import numpy as np

from id_sources import archive, by, groups, keyed, rows, save

PARAMS = ("channel_flow", "channel_area", "channel_velocity")
EPS = (0.01, 0.05, 0.10)


def numeric(v):
    p = v.props
    if any(p.get(k) in (None, "") for k in PARAMS):
        return None
    assert [p[k + "_unit"] for k in PARAMS] == ["ft^3/s", "ft^2", "ft/s"]
    return [Decimal(p[k]) for k in PARAMS]


def intersects(vals, eps=None):
    if eps is None:
        radii = [Decimal("0.5").scaleb(x.as_tuple().exponent) for x in vals]
    else:
        radii = [abs(x) * Decimal(str(eps)) for x in vals]
    q, a, u = [(x - d, x + d) for x, d in zip(vals, radii, strict=True)]
    possible = [j * k for j, k in product(a, u)]
    return max(q[0], min(possible)) <= min(q[1], max(possible))


def info(v):
    vals = numeric(v)
    if vals is None:
        return {"case": "missing"}
    q, a, u = vals
    d = {
        "case": "forward" if q > 0 else ("reverse" if q < 0 else "zero"),
        "nonpositive_area": bool(a <= 0),
        "magnitude_only": q * u < 0,
        "net_unrounded": q == a * u,
        "roundable": intersects(vals),
        "within": {str(e): intersects(vals, e) for e in EPS},
    }
    if q == 0:
        return d
    ratio = float(u * a / q)
    assert abs((v.m.velocity * v.m.area / v.m.flow) - ratio) < 1.0e-8
    d.update(
        ratio=ratio,
        # Subtract in source decimal units before converting. A true
        # 10 percent event must not round across a strict > threshold.
        signed_error=float(abs(u * a - q) / abs(q)),
        magnitude_error=float(abs(abs(u * a) - abs(q)) / abs(q)),
    )
    return d


def audit(all_rows, cache):
    events = [cache[v.id] for v in all_rows]
    origins = Counter(x["case"] for x in events)
    valid = [x for x in events if "ratio" in x]
    raw = [v for v in all_rows if "ratio" in cache[v.id]]
    out = {
        "n": len(events),
        "visits": len(groups(all_rows, "visit")),
        "cases": origins,
        "signed_pairs": len(valid),
        "opposite": sum(x["magnitude_only"] for x in valid),
    }
    if not valid:
        return out
    err = np.array([x["signed_error"] for x in valid])
    mag = np.array([x["magnitude_error"] for x in valid])
    out.update(
        over_05=int((err > 0.05).sum()),
        over_10=int((err > 0.1).sum()),
        over_05_magnitude=int((mag > 0.05).sum()),
        p50=np.median(err),
        largest=max(err),
        unrounded=sum(x["net_unrounded"] for x in valid),
        roundable=sum(x["roundable"] for x in valid),
        unexplained_05=int(
            sum(x["signed_error"] > 0.05 and not x["roundable"] for x in valid)
        ),
        over_05_visits=len(
            groups([v for v in raw if cache[v.id]["signed_error"] > 0.05], "visit")
        ),
        outside={str(e): sum(not x["within"][str(e)] for x in valid) for e in EPS},
    )
    return out


def main():
    origin = rows()
    cache = {v.id: info(v) for v in origin}
    measurements = groups(origin, "measurement")
    v = keyed(origin)
    base = [x for x in v if x.v.valid and x.m.velocity and x.m.velocity > 0]
    data = {
        "network": audit(origin, cache),
        "keyed": audit(v, cache),
        "original": audit(base, cache),
        "sites": {k: audit(g, cache) for k, g in archive().items()},
    }
    assert data["original"]["over_05"] == 27 and data["original"]["over_10"] == 9
    for name, fn in [
        ("instrument", lambda r: r.v.instrument),
        ("method", lambda r: r.v.method),
        (
            "simultaneous",
            lambda r: "multiple" if len(measurements[r.measurement]) > 1 else "one",
        ),
        (
            "distance",
            lambda r: (
                "unknown"
                if r.v.offset is None
                else ("near" if abs(r.v.offset) <= 100 else "far")
            ),
        ),
        (
            "flow",
            lambda r: (
                "zero"
                if r.m.flow == 0
                else "below1"
                if abs(r.m.flow) < 1
                else "1to10"
                if abs(r.m.flow) < 10
                else "10to100"
                if abs(r.m.flow) < 100
                else "100plus"
            ),
        ),
    ]:
        data[name] = {key: audit(items, cache) for key, items in by(origin, fn).items()}
    save("continuity", data)
    print(data["network"], data["original"])


if __name__ == "__main__":
    main()
