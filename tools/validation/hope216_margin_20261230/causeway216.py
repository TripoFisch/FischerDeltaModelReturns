"""Use relative position at the mapped transverse crossing, not the laser profile."""

from collections import defaultdict
import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, box
from shapely.ops import unary_union
from tiger216 import features, listing
from geometry216 import grid, SHAPE
from ncat216 import location
from sources216 import report, HERE, read, digest


def resolve():
    gx, gy = Transformer.from_crs(4326, 32610, always_xy=True).transform(*location())
    west, north = grid * (0, 0)
    east, south = grid * (SHAPE[1], SHAPE[0])
    frame = box(west, south, east, north)
    layers, src = listing()
    gathered = defaultdict(list)
    proof = dict(
        service=src, layers={}, sites={}, terrain=digest(HERE / "geometry.json")
    )
    for k in (2, 6):
        items, metadata = features(k)
        proof["layers"][str(k)] = dict(
            metadata, name=next(x["name"] for x in layers["layers"] if x["id"] == k)
        )
        for r in items:
            road = r["attributes"]
            if road["RTTYP"] not in ("I", "U", "S"):
                continue
            gathered[road["NAME"]].extend(
                LineString(a).intersection(frame) for a in r["geometry"]["paths"]
            )
    resolved = {}
    for name, lines in gathered.items():
        merged = unary_union(lines)

        def cross(x, merged=merged):
            cut = LineString([(x, south), (x, north)]).intersection(merged)
            if cut.is_empty:
                return None
            if cut.geom_type == "Point":
                return cut.y - gy
            if cut.geom_type == "MultiPoint":
                return float(np.median([v.y for v in cut.geoms]) - gy)
            return None

        spacing = np.arange(west + 50.0, east, 100.0)
        crossings = [cross(x) for x in spacing]
        eligible = all(v is not None for v in crossings)
        at = cross(gx)
        proof["sites"][name] = dict(
            station_offset_m=at,
            east_west=eligible,
            sections=sum(v is not None for v in crossings),
        )
        if eligible and at is not None:
            resolved[name] = lambda dx, fn=cross: fn(gx + dx)
    if not resolved:
        return proof, None
    selected = min(
        resolved, key=lambda key: abs(proof["sites"][key]["station_offset_m"])
    )
    proof["chosen"] = selected
    return proof, resolved[selected]


def pairs(field, distance, width):
    near = (abs(distance) >= 50.0) & (abs(distance) <= width)
    contrasts = []
    for col in np.unique(field[:, 3] % 30):
        use = near & (field[:, 3] % 30 == col)
        a = field[use & (distance > 0), 2]
        b = field[use & (distance < 0), 2]
        if len(a) and len(b):
            contrasts.append(float(np.median(a) - np.median(b)))
    return dict(
        columns=len(contrasts),
        north_minus_south_m=float(np.median(contrasts)) if contrasts else None,
    )


def run():
    out, location = resolve()
    if location is None:
        out.update(accepted=False, reason="No spanning crossing")
        return out
    from waterline216 import pool, describe

    observations, _ = pool()
    prior = read(HERE / "waterline.json")
    out.update(flight=digest(HERE / "waterline.json"), folds={}, accepted=True)
    for label, a in observations.items():
        b = next(v for k, v in observations.items() if k != label)
        d = lambda x: x[:, 1] - np.array([location(col) for col in x[:, 0]])
        da, db = d(a), d(b)
        left, right = np.median(a[da >= 0, 2]), np.median(a[da < 0, 2])
        held = describe(np.where(db >= 0, left, right) - b[:, 2])
        rates = prior["folds"][label]["errors"]
        earlier = {
            k: rates[k]["all"]["median_abs_m"] for k in ("flat", "free", "two_reaches")
        }
        record = out["folds"][label] = dict(
            median_north_m=float(left),
            median_south_m=float(right),
            transferred=held,
            controls=earlier,
            sections={},
        )
        out["accepted"] &= held["median_abs_m"] < min(earlier.values())
        for span in (500, 250):
            series = {str(v): pairs(a, da - v, span) for v in (-300, 0, 300)}
            record["sections"][str(span)] = series
            center = series["0"]
            supported = all(row["columns"] >= 3 for row in series.values())
            out["accepted"] &= supported and center["north_minus_south_m"] > max(
                0.12, *[series[k]["north_minus_south_m"] for k in ("-300", "300")]
            )
    return out


if __name__ == "__main__":
    assert __debug__
    result = run()
    print(result)
    report(result, "crossing")
