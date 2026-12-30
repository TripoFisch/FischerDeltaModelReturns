"""Measure transverse width before assigning an exclusive channel and pool footprint."""

import heapq
import json
import pickle
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import shapely as sh
from edge import reserve, soundings
from fdmr_plugins.dsm2.operated_quality import clock_of
from forms import CHANNELS, LEGACY, section
from replay import DATES, REFERENCE, digest
from scipy.ndimage import label
from stage import integral
from surveys import landscape, positions, transect
from terrain import DEM, LINES, UTM

OLD = Path(__file__).resolve().parents[1] / "delta_franks_edge_20261230"
VOLUME = 18.9e6
GOAL = json.loads((OLD / "bounds.json").read_bytes())["cost_mid"]["target_m2"]
FLOOR = VOLUME / GOAL
MODES = ("agree", "channel", "pool", "unheard")


def hydraulics(w):
    archive = json.loads(REFERENCE.read_bytes())["inputs"]
    levels = {n: [] for n in CHANNELS}
    ref = {}
    for d in DATES:
        p = (w if d == "11-19" else w / d) / "network.pickle"
        if digest(p) != archive[d]["water_sha256"]:
            raise ValueError("Wrong water file")
        with p.open("rb") as f:
            g, water, c, z = pickle.load(f)
        keep = clock_of(g, water) > archive[d]["issue"]
        for n in CHANNELS:
            j = g.channel_ids.index(n)
            count = int(g.net.n[j])
            f = (np.arange(count) + 0.5) / count
            levels[n].append(z[j][keep] @ np.stack((1.0 - f, f)))
            value = (g.net.length[j] / count, c[j][4])
            if n in ref:
                assert str(value) == str(ref[n])
            ref[n] = value
    out = {}
    for n in CHANNELS:
        length, pair = ref[n]
        stage = np.concatenate(levels[n])
        out[n] = []
        for i, h in enumerate(stage.T):
            t = (i + 0.5) / stage.shape[1]
            cases = {}
            for name, level in zip(
                ("zero", "low", "mid", "high"),
                (0.0, *np.quantile(h, [0.1, 0.5, 0.9])),
                strict=True,
            ):
                area = 0.0
                width = 0.0
                for s, r in zip(pair, (1.0 - t, t), strict=True):
                    area += r * integral(s[0], s[1], level)
                    width += r * np.interp(level, s[0], s[1])
                cases[name] = {
                    "level_m": float(level),
                    "top_m": float(width),
                    "section_m2": float(area),
                }
            out[n].append(
                {"station": t, "length_m": float(length), "elevations": cases}
            )
    return out


def span(wet, depth, heard):
    """Nearest wet patch on a perpendicular line with 10 m sample spacing."""
    center = len(wet) // 2
    idx = np.flatnonzero(wet)
    if not idx.size:
        return {"dry": True}
    nearest = idx[np.argmin(abs(idx - center))]
    a = b = int(nearest)
    while a and wet[a - 1]:
        a -= 1
    while b + 1 < len(wet) and wet[b + 1]:
        b += 1
    return {
        "dry": False,
        "axis_dry": not bool(wet[center]),
        "offset_m": (int(nearest) - center) * 10,
        "span_m": (b - a + 1) * 10,
        "left_m": (center - a + 0.5) * 10,
        "right_m": (b - center + 0.5) * 10,
        "area_m2": float(10 * depth[a : b + 1].sum()),
        "censored": a == 0 or b == len(wet) - 1,
        "sounded_m": int(heard[a : b + 1].sum()) * 10,
    }


def natural(tables, lines, x, y, z, mapped, heard):
    out = {}
    for n in CHANNELS:
        out[n] = []
        for row in tables[n]:
            tx, ty = transect(lines[n], row["station"])
            block = positions(x, y, tx, ty)
            bed = z[block].astype(float)
            assert len(bed) == 121
            record = {}
            for tag, h in row["elevations"].items():
                q = h["level_m"] - bed
                wet = (q > 0.0) & (np.abs(bed) < 200)
                record[tag] = {
                    "terrain": span(wet, q, heard[block]),
                    "mapped": span(wet & mapped[block], q, heard[block]),
                }
            out[n].append(record)
    return out


def grow(iy, ix, dist, allowed, count):
    """Take one connected patch. Never leap over dry pixels to fill a target."""
    use = np.flatnonzero(allowed)
    if not len(use):
        return np.zeros(0, dtype=int)
    cell = {(int(iy[j]), int(ix[j])): j for j in use}
    yr = iy[use] - iy[use].min()
    xr = ix[use] - ix[use].min()
    raster = np.zeros((int(yr.max() + 1), int(xr.max() + 1)), bool)
    raster[yr, xr] = True
    zones, _ = label(raster)
    size = np.bincount(zones[yr, xr])
    biggest = use[size[zones[yr, xr]] == size.max()]
    root = min(biggest, key=lambda j: (dist[j], j))
    queue = [(dist[root], root)]
    selected = []
    while queue and len(selected) < count:
        _, j = heapq.heappop(queue)
        v = int(iy[j]), int(ix[j])
        if cell.pop(v, None) is None:
            continue
        selected.append(j)
        y, x = v
        for loc in ((y + 1, x), (y - 1, x), (y, x - 1), (y, x + 1)):
            if loc in cell:
                k = cell[loc]
                heapq.heappush(queue, (dist[k], k))
    return np.asarray(selected, int)


def borrowers(tables, lines, x, y, z, rows, cols):
    points = sh.points(x[cols], y[rows])
    look = sh.STRtree(list(lines.values()))
    width = max(s["elevations"]["zero"]["top_m"] for a in tables.values() for s in a)
    ids, d = look.query_nearest(
        points, max_distance=width, return_distance=True, all_matches=False
    )
    closest = np.asarray(list(lines))[ids[1]]
    result = {}
    for n in CHANNELS:
        chosen = ids[0][closest == n]
        pos = sh.line_locate_point(lines[n], points[chosen], normalized=True)
        for i, row in enumerate(tables[n]):
            pick = (pos > 0) & (pos < 1) & (np.floor(pos * len(tables[n])) == i)
            q = chosen[pick]
            result[n, i] = (rows[q], cols[q], d[closest == n][pick])
    return result


def allocate(tables, candidates, wet, z, inside, width, first):
    pool = np.zeros_like(wet)

    def fill(can_use):
        return reserve(can_use, inside, -z, round(GOAL / 100), width, FLOOR, True)[0]

    if first:
        pool = fill(wet)
    own = np.zeros_like(z, dtype=np.uint8)
    details = {}
    for k, n in enumerate(CHANNELS):
        details[n] = []
        for i, row in enumerate(tables[n]):
            y, x, d = candidates[n, i]
            ix = row["elevations"]["zero"]
            top = ix["top_m"]
            area = top * row["length_m"]
            target = round(area / 100)
            ok = (d < top) & wet[y, x] & ~pool[y, x]
            use = grow(y, x, d, ok, target)
            yy, xx = y[use], x[use]
            assert not own[yy, xx].any()
            own[yy, xx] = k * 64 + i + 1
            details[n].append(
                {
                    "target_m2": area,
                    "taken_m2": len(use) * 100,
                    "outside_centered_m2": 100 * int((d[use] > top / 2).sum()),
                    "target_m3": ix["section_m2"] * row["length_m"],
                    "taken_m3": float(-100 * z[yy, xx].sum()),
                }
            )
    if not first:
        pool = fill(wet & (own == 0))
    assert (pool & (own > 0)).sum() == 0 and not ((own > 0) & ~wet).any()
    return (
        own,
        pool,
        {
            "channels": details,
            "volume_m3": float(-100 * z[pool].sum()),
            "area_m2": int(pool.sum()) * 100,
            "touches_frame": bool(pool[:, [0, -1]].any() or pool[[0, -1], :].any()),
        },
    )


def patches(mask, depth, tables, heard):
    result = {}
    for k, n in enumerate(CHANNELS):
        result[n] = []
        for i in range(len(tables[n])):
            where = mask == k * 64 + i + 1
            v = section(depth[where], FLOOR)
            v["sounded_m2"] = 100 * int(heard[where].sum())
            result[n].append(v)
    return result


def main(inputs, w, mode=None):
    x, y, z, ch, p, _, lines, mapped, origin, sha = landscape(inputs)
    z = z.astype(float)
    with ZipFile(inputs / "extract.zip") as f:
        nodes = json.loads(f.read("geometry.json"))["nodes"]
    pts = [UTM(n["lon"], n["lat"]) for n in nodes if n["id"] in p["nodes"]]
    hull = sh.MultiPoint(pts).convex_hull
    inside = sh.contains_xy(hull, x[None, :], y[:, None])
    assert sha == json.loads((LEGACY.parent / "survey.json").read_bytes())["water"]
    tables = hydraulics(w)
    mappable = (z < 0.0) & (np.abs(z) < 200)
    width = max(ch[n]["width_m"] for n in CHANNELS)
    rows, cols = np.nonzero(mappable)
    heard, report = soundings(x, y, z, rows, cols)
    if mode is not None:
        from routes import remap

        report_paths = remap(mode, x, y, z, mapped, ch, lines)
    current = natural(tables, lines, x, y, z, mapped, heard)
    data = {
        "receipt": {
            "reference_sha256": digest(LEGACY),
            "terrain": DEM,
            "line": LINES,
            "water": sha,
            "soundings": report,
            "floor_m": -FLOOR,
            "pool_m2": GOAL,
        },
        "tables": tables,
        "crossings": current,
        "allocation": {},
    }
    candidates = borrowers(tables, lines, x, y, z, rows, cols)
    assignments = {}
    spots = {}
    for kind, land in (("mapped", mappable & mapped), ("terrain", mappable)):
        components, _ = label(land)
        source = components[positions(x, y, *origin)]
        if source == 0:
            raise ValueError("Dry junction")
        for order in ("channel", "pool"):
            tag = kind + "_" + order
            own, pool, row = allocate(
                tables,
                candidates,
                components == source,
                z,
                inside,
                width,
                order == "pool",
            )
            row["near_soundings_m2"] = int(heard[own > 0].sum()) * 100
            assignments[tag] = own
            data["allocation"][tag] = row
            spots[tag] = pool
    full = assignments["mapped_channel"]
    agree = np.where(
        np.all(np.stack(list(assignments.values())) == full, axis=0), full, 0
    )
    scenarios = {
        "agree": agree,
        "channel": full,
        "pool": assignments["mapped_pool"],
        "unheard": np.where(heard, 0, agree),
    }
    data["profiles"] = {k: patches(m, -z, tables, heard) for k, m in scenarios.items()}
    if mode is not None:
        data["routes"] = report_paths
        data["profiles"] = {mode: data["profiles"]["agree"]}
    return data, (x, y, z, mapped, spots, scenarios, heard, lines)


if __name__ == "__main__":
    result, _ = main(*map(Path, sys.argv[1:3]))
    (Path(sys.argv[3]) / "geometry.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for key, val in result["allocation"].items():
        print(key, val["volume_m3"], val["near_soundings_m2"])
        for n, rows in val["channels"].items():
            print(n, " ".join(f"{k} {sum(r[k] for r in rows):.0f}" for k in rows[0]))
    for name, profiles in result["profiles"].items():
        print(
            name,
            [
                (
                    n,
                    sum(r["active"] for r in a),
                    sum(r["samples"] for r in a),
                    sum(r["shallow_n"] for r in a),
                )
                for n, a in profiles.items()
            ],
        )
