"""Bound confluence energy using the mapped directions of connected ports."""

import json
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import replay
import shapely as sh
import terrain
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import SPECS

SPANS = (50, 250, 500)
SCENES = ((250, 250), (50, 250), (500, 250), (250, 50))


def unit(v):
    n = np.linalg.norm(v)
    if n <= 1.0e-6:
        raise ValueError("Unresolved direction")
    return v / n


def toward_ends(line):
    """Always point toward an endpoint. Only incoming flow uses this direction."""
    a, b = np.array(line.coords)[[0, -1]]
    return {
        d: np.array(
            [
                unit(a - np.array(line.interpolate(min(d, line.length)).coords[0])),
                unit(b - np.array(line.interpolate(-min(d, line.length)).coords[0])),
            ]
        )
        for d in SPANS
    }


def read_geometry(g, inputs):
    path = inputs / "extract.zip"
    if terrain.digest(path) != terrain.LINES:
        raise ValueError("Unexpected geometry")
    with ZipFile(path) as archive:
        cfg = json.loads(archive.read("geometry.json"))
    coords = {r["id"]: sh.Point(*terrain.UTM(r["lon"], r["lat"])) for r in cfg["nodes"]}
    geom = {
        r["id"]: (r, line)
        for r, line in zip(cfg["elements"], cfg["lines"], strict=True)
    }
    if len(geom) != len(cfg["elements"]):
        raise ValueError("Duplicate reach")
    net = g.net
    nodes = np.r_[net.up, net.down].astype(int)
    n = len(g.channel_ids)
    ends = np.zeros((2 * n, 2))
    headings = {d: np.zeros_like(ends) for d in SPANS}
    supported = np.zeros(2 * n, dtype=bool)
    flags = Counter()
    info = {}
    for j, key in enumerate(g.channel_ids):
        if key not in geom:
            flags["unmapped"] += 1
            continue
        row, line = geom[key]
        if len(line) < 2 or row["up"] == row["down"]:
            flags["empty_or_loop"] += 1
            continue
        up = g.node_ids[net.up[j]]
        down = g.node_ids[net.down[j]]
        if (row["up"], row["down"]) != (up, down):
            flags["endpoint_mismatch"] += 1
            continue
        curve = sh.transform(sh.LineString(line), terrain.UTM, interleaved=False)
        a, b = sh.Point(curve.coords[0]), sh.Point(curve.coords[-1])
        direct = (coords[up].distance(a), coords[down].distance(b))
        reverse = (coords[up].distance(b), coords[down].distance(a))
        if all(a > b for a, b in zip(direct, reverse, strict=True)):
            curve = sh.reverse(curve)
        elif not all(a < b for a, b in zip(direct, reverse, strict=True)):
            flags["ambiguous_orientation"] += 1
            continue
        try:
            vectors = toward_ends(curve)
        except ValueError:
            flags["ambiguous_chord"] += 1
            continue
        ix = [j, j + n]
        ends[ix] = np.array(curve.coords)[[0, -1]]
        for span, h in headings.items():
            h[ix] = vectors[span]
        supported[ix] = True
        flags["supported"] += 1
        angles = np.rad2deg(
            np.arccos(np.clip(np.sum(vectors[50] * vectors[500], axis=1), -1, 1))
        )
        info[key] = {
            "length_ratio": float(curve.length / net.length[j]),
            "heading_difference_deg": angles.tolist(),
        }
    groups = defaultdict(list)
    for i, node in enumerate(nodes):
        groups[node].append(i)
    eligible = []
    starts = {}
    failure = Counter()
    row_of = np.full(net.nodes, -1, dtype=int)
    for node, ix in groups.items():
        if len(ix) < 3:
            continue
        if not supported[ix].all():
            failure["unsupported_arm"] += 1
            continue
        pairs = ends[ix][:, None, :] - ends[ix][None, :, :]
        distance = np.linalg.norm(pairs, axis=2).max()
        if distance > 250:
            failure["separated_ends"] += 1
            continue
        starts[node] = distance
        row_of[node] = len(starts) - 1
        eligible.extend(ix)
    if not eligible:
        raise ValueError("Unresolved network")
    stations = {}
    for s, spec in SPECS.items():
        key = spec["channel"]
        j = g.channel_ids.index(key)
        stations[s] = {
            "id": int(key),
            "axis": info.get(key),
            "ends": [
                {
                    "node": int(g.node_ids[k]),
                    "joins": [int(g.channel_ids[i % n]) for i in groups[k]],
                    "supported": k in starts,
                    "max_end_gap_m": starts.get(k),
                }
                for k in (net.up[j], net.down[j])
            ],
        }
    report = {
        "line_hash": terrain.LINES,
        "reach_counts": flags,
        "omitted_nodes": failure,
        "accepted_nodes": len(starts),
        "strict_nodes": int(np.sum(np.asarray(list(starts.values())) <= 50)),
        "mapped_model_length_ratio": np.percentile(
            [z["length_ratio"] for z in info.values()], [0, 10, 50, 90, 100]
        ).tolist(),
        "angle_50_vs_500_deg": np.percentile(
            [z["heading_difference_deg"] for z in info.values()], [0, 10, 50, 90, 100]
        ).tolist(),
        "monitors": stations,
    }
    ids = np.array(eligible)
    return report, {
        "arm": ids % n,
        "end": ids // n,
        "node": row_of[nodes[ids]],
        "direction": {d: v[ids] for d, v in headings.items()},
        "gap": np.array(list(starts.values())),
    }


def allocate(node, heading, toward, section, allowed):
    """Energy and port shares for one step, with positive discharge into a node."""
    flux = np.asarray(toward, dtype=float)
    if not np.isfinite(flux + section).all():
        raise ValueError("Invalid discharge or area")
    n = len(allowed)

    def total(a):
        return np.bincount(node, weights=a, minlength=n)

    recv = np.maximum(-flux, 0.0)
    incoming = np.maximum(flux, 0.0)
    arriving = total(incoming)
    leaving = total(recv)
    ok = (
        allowed
        & (total((incoming > 0).astype(float)) >= 2)
        & (arriving > 0)
        & (leaving > 0)
        & (total((section <= 0).astype(float)) == 0)
    )
    w = np.divide(
        incoming, arriving[node], out=np.zeros_like(incoming), where=arriving[node] > 0
    )
    u = np.divide(incoming, section, out=np.zeros_like(incoming), where=section > 0)
    energy = total(w * u**2)
    parallel = total(w * u) ** 2
    directed = total(w * u * heading[:, 0]) ** 2 + total(w * u * heading[:, 1]) ** 2
    variance = np.array(
        [np.maximum(energy - parallel, 0.0), np.maximum(energy - directed, 0.0), energy]
    )
    power = variance * (500 * np.minimum(arriving, leaving) * ok)
    if (
        np.max(power[0] - power[1]) > 1e-7
        or np.any(power[1] > power[2])
        or not np.isfinite(power).all()
    ):
        raise ValueError("Power limit")
    share = np.divide(
        recv, leaving[node], out=np.zeros_like(recv), where=leaving[node] > 0
    )
    return power, share, ok


def inspect(water, inputs, date):
    if date not in replay.DATES:
        raise ValueError("Unexpected date")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][date]
    path = (water if date == "11-19" else water / date) / "network.pickle"
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Water changed")
    with path.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    report, ports = read_geometry(g, inputs)
    clock = oq.clock_of(g, w)
    if (
        np.any(np.diff(clock) != 300)
        or clock[-1] != ref["last"]
        or ref["issue"] not in clock
    ):
        raise ValueError("Clock changed")
    n = np.flatnonzero(clock > ref["issue"])
    arm = ports["arm"]
    end = ports["end"]
    node = ports["node"]
    length = np.asarray(g.net.length)[arm]
    stations = {s: arm == g.channel_ids.index(r["channel"]) for s, r in SPECS.items()}
    scenarios = {}
    for span, distance in SCENES:
        allowed = ports["gap"] <= distance
        total = np.zeros(3)
        energies = {s: np.zeros(3) for s in stations}
        support = Counter()
        active = 0
        worst = 0.0
        maximum = 0.0
        for k in n:
            incoming = np.asarray(w.flow[k, arm, end], float) * (2 * end - 1)
            area = w.volume[k, arm] / length
            power, share, ok = allocate(
                node, ports["direction"][span], incoming, area, allowed
            )
            total += power.sum(axis=1) * 300
            active += int(ok.sum())
            maximum = max(maximum, power[1].max())
            into = power[:, node] * share
            error = abs(into.sum(axis=1) - power.sum(axis=1)) / np.maximum(
                1, power.sum(axis=1)
            )
            worst = max(worst, error.max())
            for s, mask in stations.items():
                if not mask.any():
                    continue
                amount = into[:, mask].sum(axis=1)
                energies[s] += amount * 300
                support[s] += int(amount[1] > 1.0e-9)
        if worst > 1e-11:
            raise ValueError("Unbalanced power")
        scenarios[f"heading{span}_ends{distance}"] = {
            "network_GJ": (total / 1.0e9).tolist(),
            "node_ticks": active,
            "largest_node_watts": maximum,
            "relative_error": worst,
            "monitors": {
                s: {
                    "GJ": (e / 1.0e9).tolist(),
                    "positive": support[s],
                    "share": support[s] / len(n),
                }
                for s, e in energies.items()
            },
        }
    return report, {
        "water_sha256": ref["water_sha256"],
        "steps": len(n),
        "exposures": scenarios,
    }


if __name__ == "__main__":
    rows = {}
    for date in replay.DATES:
        geometry, trial = inspect(Path(sys.argv[1]), Path(sys.argv[2]), date)
        output = trial["exposures"]["heading250_ends250"]
        print(
            date,
            output["network_GJ"],
            {s: r["positive"] for s, r in output["monitors"].items()},
            flush=True,
        )
        if rows and rows["geometry"] != geometry:
            raise ValueError("Geometry changed")
        rows["geometry"] = geometry
        rows[date] = trial
    print(geometry)
    rows["eligible"] = [
        s
        for s in ("RVB", "MAL")
        if all(
            rows[d]["exposures"]["heading250_ends250"]["monitors"][s]["positive"] > 0
            for d in ("11-02", "11-19")
        )
    ]
    print("Supported primary sites", rows["eligible"])
    with Path(sys.argv[3]).open("x") as f:
        f.write(
            json.dumps(rows, indent=2, allow_nan=False, default=lambda x: x.item())
            + "\n"
        )
