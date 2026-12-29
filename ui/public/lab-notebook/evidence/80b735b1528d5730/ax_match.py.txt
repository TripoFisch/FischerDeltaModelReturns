"""Project only onto the same registered river. Compare the exact same offsets."""

from __future__ import annotations

import numpy as np
from fdmr_plugins.river_routing.centreline import nearest
from id_location import signed
from im_geometry import length, line, mapping
from im_masks import THRESHOLDS

from ax_sources import (
    BASES,
    TO_WGS84,
    anchors,
    base_of,
    combine,
    grid_xy,
    read,
    save,
    sites,
    summary,
    survey_rows,
    waters,
    xy,
)


def stress():
    registry = read("inputs")["connections"]
    records = {}
    angle = np.arange(24) * np.pi / 12.0
    for tag, r in anchors().items():
        k = r["reach"]
        key = r["field"]
        origin = r["registered_m"]
        base = r["closest_m"]
        source = registry[tag]
        axis = line(k)
        stats = {}
        for radius in (10, 30, 100):
            x, y = grid_xy(key)
            loc = TO_WGS84.transform(
                x + radius * np.cos(angle), y + radius * np.sin(angle)
            )
            ab = np.array([nearest(axis, u, v) for u, v in zip(*loc, strict=True)])
            s, e = ab.T
            sign = (np.sign(s - origin) == np.sign(base - origin)).all()
            steps = abs(s - origin)
            first = np.sum(s <= axis.chainage[0] + 1.0e-4)
            last = np.sum(s >= axis.length - 1.0e-4)
            stats[str(radius)] = {
                "low": min(s),
                "high": max(s),
                "min_abs": min(steps),
                "max_abs": max(steps),
                "max_cross": max(e),
                "same_sign": sign,
                "start": first,
                "end": last,
            }
        largest = stats["100"]
        bounded = origin + float(np.clip(base - origin, -100.0, 100.0))
        stable = bool(
            largest["same_sign"]
            and largest["min_abs"] >= 100
            and not source["proxy"]
            and not largest["start"]
            and not largest["end"]
            and r["transverse_m"] < 100
        )
        records[tag] = {
            "tests": stats,
            "origin": origin,
            "proxy": source["proxy"],
            "stable": stable,
            "candidate": {
                "registered": origin,
                "projected": base,
                "guarded": base_of(r, "guarded"),
                "bounded": bounded,
                "stable": base if stable else origin,
            },
        }
    return records


def distances(key):
    return {
        "neighborhood": np.arange(-400, 401, 10, dtype=float),
        "survey": np.asarray([signed(v.v) for v in survey_rows(key)]),
    }


def matched(row, delta, env):
    reach = row["reach"]
    out = {}
    support = {}
    for name in BASES:
        origin = base_of(row, name)
        s = origin + delta
        eligible = (s >= 0) & (s <= min(length(reach), line(reach).length))
        x = xy(reach, s)
        d = env.distance(x)
        d[~eligible] = np.nan
        out[name] = d
        support[name] = {
            "in_extent": int(eligible.sum()),
            "in_frame": int(np.isfinite(d).sum()),
            "extrapolated": int(np.sum((s < line(reach).chainage[0]) & np.isfinite(d))),
        }
    paired = np.all(np.isfinite(list(out.values())), axis=0)
    firm = paired.copy()
    for name in BASES:
        firm &= base_of(row, name) + delta >= line(reach).chainage[0]
    sets = {
        "available": np.ones(len(delta), dtype=bool),
        "matched": paired,
        "inside": firm,
    }
    return {
        "support": support,
        "total": len(delta),
        **{
            mode: {name: summary(d[pick]) for name, d in out.items()}
            for mode, pick in sets.items()
        },
    }


def score(year):
    keys = sites()
    results = {}
    for frame in dict.fromkeys(keys.values()):
        masks = waters(frame, year)
        for key, site in keys.items():
            if site != frame:
                continue
            row = mapping()[key]
            results[key] = {
                str(h): {
                    name: matched(row, d, mask) for name, d in distances(key).items()
                }
                for h, mask in masks.items()
            }
    aggregate = {}
    for h in map(str, THRESHOLDS):
        total = {}
        for group in ("neighborhood", "survey"):
            total[group] = {}
            for mode in ("matched", "inside", "available"):
                scores = {
                    name: combine([v[h][group][mode][name] for v in results.values()])
                    for name in BASES
                }
                total[group][mode] = scores
        aggregate[h] = total
    return {"stations": results, "aggregate": aggregate}


if __name__ == "__main__":
    from ax_lock import complete

    complete()
    save("projection", stress())
    for y in (2020, 2022):
        save("matched-" + str(y), score(y))
