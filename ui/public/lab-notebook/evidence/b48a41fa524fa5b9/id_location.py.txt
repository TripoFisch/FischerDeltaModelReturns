"""Station markers, reported section distances and actual along-river gauge intervals."""

from collections import Counter
from itertools import combinations, pairwise

import numpy as np
from sv_routes import routes

from id_sources import archive, groups, save


def meters(a, b):
    lon, lat = np.deg2rad(a)
    x, y = np.deg2rad(b)
    h = (
        np.sin(0.5 * (lat - y)) ** 2
        + np.cos(lat) * np.cos(y) * np.sin(0.5 * (lon - x)) ** 2
    )
    return 12742000.0 * np.arcsin(np.sqrt(min(h, 1.0)))


def signed(v):
    if v.direction == "AtTheGage" and v.offset in (None, 0.0):
        return 0.0
    if (
        v.direction in ("Upstream", "Downstream")
        and v.offset is not None
        and v.offset >= 0
    ):
        return (-1.0 if v.direction == "Upstream" else 1.0) * v.offset
    return None


def path(v):
    if not v:
        return {}
    markers = {r.point for r in v if r.point}
    span = max((meters(a, b) for a, b in combinations(markers, 2)), default=0.0)
    a = [abs(r.v.offset) for r in v if r.v.offset is not None]
    b = [signed(r.v) for r in v]
    c = [x for x in b if x is not None]
    d = sorted(v, key=lambda r: (r.t, r.id))
    counts = Counter(r.t for r in d)
    moves = 0
    pairs = 0
    flips = 0
    for left, right in pairwise(d):
        if counts[left.t] > 1 or counts[right.t] > 1:
            continue
        x, y = signed(left.v), signed(right.v)
        if x is None or y is None:
            continue
        pairs += 1
        moves += int(abs(x - y) > 100)
        flips += int(x * y < 0)
    return {
        "n": len(v),
        "markers": len(markers),
        "span_m": span,
        "directions": Counter(r.v.direction for r in v),
        "methods": len({r.v.method for r in v}),
        "signed_rows": len(c),
        "signed_distances": len(set(c)),
        "span_offset_m": (max(c) - min(c)) if c else None,
        "max_offset_m": max(a) if a else None,
        "min_signed_m": min(c) if c else None,
        "max_signed_m": max(c) if c else None,
        "visit_count": len(groups(v, "visit")),
        "pairs": pairs,
        "moves_over_100m": moves,
        "changed_side": flips,
    }


def along(data):
    rec = {}
    for key, (gs, dist, _) in routes().items():
        for g in gs:
            d = data.get(g.place_site)
            if not d:
                continue
            at = dist[g.site]
            other = [
                abs(at - x)
                for name, x in dist.items()
                if name != g.site and name in {u.site for u in gs}
            ]
            gap = min(other) if other else None
            maximum = d["max_offset_m"]
            frac = maximum / gap if gap and maximum is not None else None
            rec[key + "/" + g.site] = {
                "field": g.place_site,
                "nearest_gap_m": gap,
                "max_ratio": frac,
            }
    return rec


if __name__ == "__main__":
    s = {k: path(v) for k, v in archive().items() if v}
    z = along(s)
    summary = {
        "one_marker": sum(t["markers"] == 1 for t in s.values()),
        "several_signed": sum(t["signed_distances"] > 1 for t in s.values()),
        "total_pairs": sum(t["pairs"] for t in s.values()),
        "over_100": sum(t["moves_over_100m"] for t in s.values()),
        "crossing": sum(t["changed_side"] for t in s.values()),
        "active_with_gap": sum(r["max_ratio"] is not None for r in z.values()),
    }
    print(
        summary,
        sorted(
            ((v["max_ratio"], k) for k, v in z.items() if v["max_ratio"] is not None),
            reverse=True,
        )[:3],
    )
    save("locations", {"network": summary, "sites": s, "active": z})
