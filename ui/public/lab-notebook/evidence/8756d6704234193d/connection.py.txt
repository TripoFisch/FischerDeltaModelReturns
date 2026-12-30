"""Connect three distant arms by wet paths and check both sides of the dry strip."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from passages import OLD
from profile216 import ARMS
from routes import trace
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from surveys import landscape
from terrain import UTM

ROOT = Path(__file__).resolve().parent
WINDOW = (slice(260, 840), slice(55, 755))


class Wet:
    """Edges require both shared corners to be wet. All lengths use 10 m cells."""

    def __init__(self, depth, mode):
        r, c = np.nonzero(depth > 0)
        self.rc = np.column_stack((r, c))
        ids = np.full(depth.shape, -1, dtype=np.int32)
        ids[r, c] = np.arange(len(r))
        self.ids = ids
        weights = depth[r, c] ** (-5.0 / 3.0) if mode == "deep" else np.ones(len(r))
        pieces = []
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            y, x = r + dy, c + dx
            ok = (y < depth.shape[0]) & (x >= 0) & (x < depth.shape[1])
            a, b, i, j = r[ok], c[ok], y[ok], x[ok]
            both = (ids[i, j] >= 0) & (ids[a, j] >= 0) & (ids[i, b] >= 0)
            u, v = ids[a[both], b[both]], ids[i[both], j[both]]
            pieces.append((u, v, (weights[u] + weights[v]) * 5 * np.hypot(dy, dx)))
        a, b, c = (np.concatenate(v) for v in zip(*pieces, strict=True))
        self.net = coo_matrix((c, (a, b)), shape=(len(r), len(r))).tocsr()

    def tree(self, anchors):
        ids = [self.ids[tuple(a)] for a in anchors]
        if min(ids) < 0 or len(set(ids)) != 3:
            raise ValueError("Invalid anchors")
        dist, preds = dijkstra(
            self.net, directed=False, indices=ids, return_predecessors=True
        )
        totals = dist.sum(axis=0)
        root = np.argmin(totals)
        if not np.isfinite(totals[root]):
            return None
        used = set()
        arms = []
        for src, pred in zip(ids, preds, strict=True):
            chain = [root]
            while chain[-1] != src:
                step = int(pred[chain[-1]])
                assert step >= 0 and step not in used
                used.add(step)
                chain.append(step)
            arms.append(self.rc[chain])
        return arms


def nearest(depth, x, y, target):
    d = np.hypot(x[None, :] - target[0], y[:, None] - target[1])
    ok = (d <= 200.0) & (depth >= 1.5)
    if not np.any(ok):
        return None
    return np.unravel_index(np.argmin(np.where(ok, d, np.inf)), d.shape)


def chord(path, length):
    steps = 10.0 * np.linalg.norm(np.diff(path, axis=0), axis=1)
    station = np.r_[0.0, np.cumsum(steps)]
    if station[-1] < length:
        return None
    dy, dx = [np.interp(length, station, a) - a[0] for a in path.T]
    return (np.array([dx, -dy]) / np.hypot(dx, dy)).tolist()


def path_length(path):
    return float(10.0 * np.linalg.norm(np.diff(path, axis=0), axis=1).sum())


def measure(arms, depth, x, y, ref, center):
    if arms is None:
        return {"problem": "disconnected"}
    r, c = arms[0][0]
    result = {
        "meeting_m": [float(x[c]), float(y[r])],
        "shift_m": float(np.hypot(x[c] - center[0], y[r] - center[1])),
        "arms": {},
    }
    for key, path in zip(ARMS, arms, strict=True):
        stats = {
            "path_rc": path.tolist(),
            "length_m": path_length(path),
            "touches_edge": bool(
                np.any((path == 0) | (path == np.asarray(depth.shape) - 1))
            ),
            "minimum_depth_m": float(depth[tuple(path.T)].min()),
            "at_100": chord(path, 100.0),
            "at_200": chord(path, 200.0),
        }
        stats["gap_m"] = {
            k: float(10 * np.min(np.linalg.norm(path - np.array(v), axis=1)))
            for k, v in ref.items()
        }
        result["arms"][key] = stats
    return result


def barrier(depth, x, y, pair, axis):
    a, b = [nearest(depth, x, y, (x[c], y[r])) for r, c in pair.values()]
    if a is None or b is None:
        return {"problem": "missing endpoint"}
    a, b = np.array(a), np.array(b)
    mid = (a + b) / 2
    rr, cc = np.indices(depth.shape)
    along = (cc - mid[1]) * axis[0] * 10.0 - (rr - mid[0]) * axis[1] * 10.0
    seg = np.linspace(a, b, round(10 * np.linalg.norm(a - b)) + 1)
    raw = depth[tuple(np.rint(seg).astype(int).T)]
    starts = np.flatnonzero(np.diff(np.r_[0, raw == 0, 0]))
    spans = (starts[1::2] - starts[::2]).tolist()
    result = {
        "ends": [a.tolist(), b.tolist()],
        "distance_m": float(10 * np.linalg.norm(a - b)),
        "dry_runs_m": spans,
        "between": {},
    }
    for tag, sign in (("southwest", -1), ("northeast", 1)):
        for minimum in (0, 1, 1.5):
            valid = (depth >= minimum) & (along * sign >= -75.0)
            key = f"{tag}-{minimum}"
            try:
                py, px = trace(np.where(valid, depth, 0.0), tuple(a), tuple(b), "short")
            except ValueError as err:
                result["between"][key] = {"problem": str(err)}
                continue
            path = np.column_stack((py, px))
            result["between"][key] = {
                "length_m": path_length(path),
                "path_rc": path.tolist(),
                "edge": bool(
                    np.any((path == 0) | (path == np.asarray(depth.shape) - 1))
                ),
            }
    return result


def inspect(inputs):
    x, y, z, _, _, _, lines, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    earlier = ROOT.parent / "delta_franks_arms_20261230"
    profile = json.loads((earlier / "junction_depth.json").read_bytes())
    base = json.loads((OLD / "junction.json").read_bytes())
    center = UTM(*base["position"])
    sy, sx = WINDOW
    z = z[sy, sx].astype(float)
    x, y = x[sx], y[sy]
    water = water[sy, sx]
    with ZipFile(inputs / "extract.zip") as f:
        geo = json.loads(f.read("geometry.json"))
    out = {"center": list(center), "ports": {}, "masks": {}}
    goals = {name: {} for name in ("600", "900", "end")}
    for r in geo["elements"]:
        n = str(r["id"])
        if n not in ARMS:
            continue
        assert 216 in (r["up"], r["down"])
        line = lines[int(n)]
        flip = np.linalg.norm(np.subtract(line.coords[0], center)) > np.linalg.norm(
            np.subtract(line.coords[-1], center)
        )
        if flip:
            line = line.reverse()
        assert line.length > 900.0
        out["ports"][n] = {
            "next": r["up"] if r["down"] == 216 else r["down"],
            "axis_m": line.length,
            "model_m": r["end_m"],
        }
        for name, rows in goals.items():
            rows[n] = line.interpolate(
                line.length if name == "end" else float(name)
            ).coords[0]
    axis = np.subtract(*base["arms"]["264"][::-1])
    axis = axis / np.linalg.norm(axis)
    for mask in ("mapped", "terrain"):
        valid = (z < 0.0) & (z > -200)
        if mask == "mapped":
            valid &= water
        wet = np.where(valid, -z, 0.0)
        pair = {
            n: [v["points"]["264"][0] - sy.start, v["points"]["264"][1] - sx.start]
            for n, v in profile[mask][1].items()
            if n in ("deep", "nearest")
        }
        split = barrier(wet, x, y, pair, axis)
        print(
            mask,
            "gap",
            split["dry_runs_m"],
            [
                (k, round(v.get("length_m", 0)), v.get("problem"))
                for k, v in split["between"].items()
            ],
        )
        m = out["masks"][mask] = {
            "probes": pair,
            "strip": split,
            "anchors": {},
            "tests": {},
        }
        for name, rows in goals.items():
            points = [nearest(wet, x, y, rows[n]) for n in ARMS]
            m["anchors"][name] = [
                list(map(int, a)) if a is not None else None for a in points
            ]
        for cost in ("short", "deep"):
            for minimum in (1, 0, 1.5):
                depth = np.where(wet >= minimum, wet, 0.0)
                net = Wet(depth, cost)
                for name, anchors in m["anchors"].items():
                    key = f"{cost}-{minimum}-{name}"
                    if None in anchors:
                        m["tests"][key] = {"problem": "anchor missing"}
                        continue
                    paths = net.tree(anchors)
                    result = measure(paths, depth, x, y, pair, center)
                    m["tests"][key] = result
                    if minimum == 1:
                        if paths is None:
                            print(mask, key, "disconnected")
                        else:
                            print(
                                mask,
                                key,
                                round(result["shift_m"]),
                                np.round(result["meeting_m"]),
                                [round(a["length_m"]) for a in result["arms"].values()],
                                {
                                    n: round(v)
                                    for n, v in result["arms"]["264"]["gap_m"].items()
                                },
                            )
    return out


if __name__ == "__main__":
    result = inspect(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "tree.json").write_text(
        json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n"
    )
