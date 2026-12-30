"""Transverse alignments independent of the level map. No new closed face."""

from collections import defaultdict
import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, box
from shapely.ops import unary_union
from scipy.stats import binned_statistic
from local216 import read_layer
from geometry216 import grid, SHAPE, relief
from cloud216 import point_groups
from ncat216 import location
from waterline216 import pool, describe
from causeway216 import pairs
from sources216 import report, HERE, read, digest


def projected():
    x, y = Transformer.from_crs(4326, 32610, always_xy=True).transform(*location())
    ix = np.arange(SHAPE[1])
    iy = np.arange(SHAPE[0])
    xx, yy = grid * (ix + 0.5, 0 * ix)
    u, v = grid * (iy * 0, iy + 0.5)
    return xx - x, v - y


def locate():
    x, y = Transformer.from_crs(4326, 32610, always_xy=True).transform(*location())
    left, top = grid * (0, 0)
    right, bottom = grid * (SHAPE[1], SHAPE[0])
    clip = box(left, bottom, right, top)
    point = projected()[0]
    evidence = dict(layers={}, coverage={})
    eligible = {}
    for layer in (8, 9):
        features, meta = read_layer(layer)
        evidence["layers"][str(layer)] = meta
        groups = defaultdict(list)
        for f in features:
            key = f["attributes"]["NAME"] or "unnamed"
            lines = [LineString(p).intersection(clip) for p in f["geometry"]["paths"]]
            groups[key].extend(lines)
        for label, paths in list(groups.items()) + [
            ("network", sum(groups.values(), []))
        ]:
            if label == "network" and any(
                key.startswith(str(layer) + "-") for key in eligible
            ):
                continue
            name = str(layer) + "-" + label
            lines = unary_union(paths)
            offsets = []
            for dx in point:
                cut = lines.intersection(LineString([(x + dx, bottom), (x + dx, top)]))
                value = np.nan
                if not cut.is_empty:
                    if cut.geom_type == "Point":
                        value = cut.y - y
                    elif cut.geom_type == "MultiPoint":
                        options = [q.y for q in cut.geoms]
                        if max(options) - min(options) < 60.0:
                            value = float(np.median(options)) - y
                offsets.append(value)
            heights = np.array(offsets)
            valid = np.isfinite(heights)
            spanning = bool(valid[:100].all())
            evidence["coverage"][name] = dict(
                western_columns=int(valid[:100].sum()),
                full=int(valid.sum()),
                span=spanning,
            )
            if spanning:
                eligible[name] = heights
    return evidence, eligible


def laser(name):
    points = list(point_groups())
    k, h, c, s = (np.concatenate([p[i] for p in points]) for i in (2, 3, 4, 6))
    flat = np.rint(relief()["median"] * 100) == 389
    keep = flat.ravel()[k] & (s == int(name))
    return k[keep], h[keep], c[keep]


def fine(profile, data):
    x, y = projected()
    d = y[:, None] - profile
    k, h, c = data
    near = abs(d.ravel()[k]) < 20.0
    out = dict(classes={}, diff={})
    for label in ("2", "1", "9", "17", "20", "7"):
        levels = h[near & (c == int(label))]
        out["classes"][label] = dict(
            n=len(levels), p50_m=float(np.median(levels)) if len(levels) else None
        )
    wet = c == 9
    med = binned_statistic(
        k[wet], h[wet], statistic="median", bins=np.arange(d.size + 1)
    ).statistic.reshape(SHAPE)
    for span in (100, 150):
        byspan = out["diff"][str(span)] = {}
        for shift in (-300, 0, 300):
            offsets = d - shift
            differences = []
            for col in np.nonzero(np.isfinite(profile))[0]:
                delta = offsets[:, col]
                visible = (
                    np.isfinite(med[:, col])
                    & (abs(delta) > 20.0)
                    & (abs(delta) <= span)
                )
                if (visible & (delta > 0)).any() and (visible & (delta < 0)).any():
                    top = np.median(med[visible & (delta > 0), col])
                    low = np.median(med[visible & (delta < 0), col])
                    differences.append(float(top - low))
            byspan[str(shift)] = dict(
                n=len(differences),
                p10_50_90=np.percentile(differences, [10, 50, 90]).tolist()
                if differences
                else [],
            )
    return out


def run():
    result, lines = locate()
    result.update(tests={}, passes=[], source=digest(HERE / "crossing.json"))
    prior = read(HERE / "waterline.json")
    if not lines:
        return result
    squares = pool()[0]
    raw = {label: laser(label) for label in squares}
    for name, profile in lines.items():
        cases = result["tests"][name] = {}
        passed = True
        coord = projected()[0]

        def signed(arr):
            return arr[:, 1] - np.interp(arr[:, 0], coord, profile)

        for k, a in squares.items():
            b = next(v for j, v in squares.items() if j != k)
            da, db = map(signed, (a, b))
            case = cases[k] = dict(
                height=fine(profile, raw[k]),
                sections={},
                full=bool(np.isfinite(np.r_[da, db]).all()),
            )
            for width in (250, 500):
                case["sections"][str(width)] = {
                    str(s): pairs(a, da - s, width) for s in (-300, 0, 300)
                }
            for span, controls in case["height"]["diff"].items():
                if min(v["n"] for v in controls.values()) < 20:
                    passed = False
                    continue
                passed &= controls["0"]["p10_50_90"][1] > max(
                    0.12,
                    controls["300"]["p10_50_90"][1],
                    controls["-300"]["p10_50_90"][1],
                )
            if not case["full"] or not (min(da) < 0 < max(da)):
                passed = False
                continue
            top, bottom = np.median(a[da >= 0, 2]), np.median(a[da < 0, 2])
            case["transfer"] = describe(np.where(db > 0, top, bottom) - b[:, 2])
            earlier = prior["folds"][k]["errors"]
            passed &= case["transfer"]["median_abs_m"] < min(
                earlier[p]["all"]["median_abs_m"]
                for p in ("flat", "free", "two_reaches")
            )
        if passed:
            result["passes"].append(name)
    return result


if __name__ == "__main__":
    assert __debug__
    out = run()
    print(out["coverage"], out["passes"])
    for key, rows in out["tests"].items():
        for k, r in rows.items():
            print(key, k, r.get("transfer"), r["height"]["classes"])
            print(r["height"]["diff"]["100"])
            print(r["height"]["diff"]["150"]["0"])
            print(r["sections"]["250"]["0"])
    report(out, "rail")
