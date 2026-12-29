"""Verified geospatial inputs and unmodified native channel handoff."""

import json
import os
import tomllib
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch as temporary
from zipfile import ZipFile

import axis_profile as axis
import h5py
import numpy as np
import prism_domain as survey
import shapely as sh
from fdmr_plugins.fvcom import mesh
from fdmr_runner import bay, handoff
from pyproj import Transformer

from read_gate_plot import lock, sha, write

ROOT = Path(os.environ["ROOT"])
PRISM = Path(os.environ["PRISM"])
ATLAS = Path(os.environ["ATLAS"])
RIMS = Path(os.environ["RIMS"])
NAIP = Path(os.environ["NAIP"])
FLATS = Path(os.environ["FLATS"])
INTERTIDAL = Path(os.environ["INTERTIDAL"])
REGION = ROOT / "regions/sf-bay-delta"
CHANNELS = Path(os.environ["POOL"]) / "frozen-20261204/run/output/hist_fc_mss.h5"
CFG = tomllib.loads((REGION / "bay.toml").read_text())
CASES = ("original", "full", "sleeve")
PROJ = Transformer.from_crs(4326, 32610, always_xy=True)
DWR = Transformer.from_crs(26910, 32610, always_xy=True)
ORIENT = Transformer.from_crs(32610, 4326, always_xy=True)

with chdir(RIMS), temporary.dict(os.environ, {"ST": str(NAIP)}):
    from importlib import import_module

    coast = import_module("coastcheck")
    history = import_module("history")
    simplify = import_module("simplify")
    outlines = import_module("outlines")
assert history.WORK == NAIP and history.CFG == CFG["mesh"]
assert survey.GRID.target_crs.to_epsg() == 26910


def load(q):
    return json.loads(Path(q).read_bytes())


def region(name):
    return load(REGION / (name + ".json"))


def tx(geom, projector=PROJ):
    return sh.transform(geom, projector.transform, interleaved=False)


def network():
    from hashlib import sha256

    saved = axis.records()
    with ZipFile(axis.ROOT / "extract.zip") as file:
        raw = json.loads(file.read("geometry.json"))
    assert raw["reach"] == "delta" and raw["network"]
    assert len(raw["lines"]) == len(raw["elements"]) == len(saved)
    with h5py.File(CHANNELS, "r") as f:
        channel = f["hydro/input/channel"][:]
        gate = f["hydro/input/gate"][:]
    lookup = {int(e["chan_no"]): e for e in channel}
    assert len(lookup) == len(channel)
    evidence = {
        "input": axis.EXTRACT,
        "dwr": sha(axis.FILE),
        "dwr_hydro_inputs": str(CHANNELS.name),
        "channel_sha256": sha256(channel.tobytes()).hexdigest(),
        "gate_sha256": sha256(gate.tobytes()).hexdigest(),
        "checks": {},
        "missing": sorted(lookup.keys() - saved.keys()),
    }
    active = set()
    features = axis.shapes()
    independent = {}
    for i, (row, line) in enumerate(zip(raw["elements"], raw["lines"], strict=True)):
        k = row["id"]
        assert saved[k] == (row, line)
        check = {"i": i, "up": row["up"], "down": row["down"]}
        if k not in lookup:
            check["unverified"] = "absent from historical hydraulic input"
        else:
            e = lookup[k]
            if (e["upnode"], e["downnode"]) != (row["up"], row["down"]):
                check["unverified"] = "endpoint mismatch"
                check["original"] = [int(e["upnode"]), int(e["downnode"])]
            else:
                active.add(k)
            check["length_mismatch_m"] = float(
                abs(e["length"] * 0.3048 - (row["end_m"] - row["start_m"]))
            )
            record, src = axis.draw(k, saved, *features)
            if "native" in src:
                independent[k] = tx(src["native"], DWR)
                check["axis"] = {
                    "vertices": record["source_count"],
                    "start_gap_m": float(record["gap_up"]),
                    "end_gap_m": float(record["gap_down"]),
                    "published_reproduced": bool(record["reproduced"]),
                }
            else:
                check["axis_error"] = record["error"]
        evidence["checks"][str(k)] = check
    gates = []
    for g in raw["gates"]:
        marks = [
            r for r in gate if r["name"].decode().strip().lower() == g["name"].lower()
        ]
        confirmed = any(
            int(r["to_node"]) == g["node"]
            and (
                "channel" not in g
                or r["from_identifier"].decode().strip() == str(g["channel"])
            )
            for r in marks
        )
        gates.append(dict(g, confirmed=confirmed))
    evidence.update(
        total=len(saved),
        verified=len(active),
        gates=gates,
        independent=len(independent),
    )
    return raw, independent, evidence, active


def bank():
    raw = sh.geometry.shape(
        region("display_water")["geojson"]["features"][0]["geometry"]
    )
    if not raw.is_valid:
        raw = sh.make_valid(raw, method="structure", keep_collapsed=False)
    # Include the whole east cut. The earlier aerial study's smaller
    # comparison rectangle ends just upstream of Browns Island.
    wet = tx(raw.intersection(sh.box(-123.12, 37.35, -121.68, 38.55)))
    assert wet.is_valid
    sh.prepare(wet)
    return wet


def patches():
    with chdir(RIMS):
        entry, _model, _bank, _bbox = coast.regions()
    samples = load(RIMS / "tiles.json")["views"]
    target = {}
    for key, (group, idx) in coast.PANELS.items():
        piece = sorted(sh.get_parts(entry[group]), key=lambda a: -a.area)[idx]
        witness = samples[key]["source"]
        assert abs(piece.area - witness["area_m2"]) < 0.1 and piece.contains(
            tx(sh.Point(*witness["inside_lonlat"]))
        )
        sh.prepare(piece)
        target[key] = piece
    return target


def joint(name, net):
    assert name in CASES
    with chdir(RIMS):
        g, _, _meta = simplify.active_mesh(name)
    first = mesh.classify(g, CFG["mesh"]["open_sea"], CFG["mesh"]["handoffs"])
    data = mesh.geometry(g, "bay", first)
    spec = handoff.network_to_mesh("delta", net, "bay", data)
    near = CFG.get("join", {}).get("cut_edges_m", 400.0)
    edges = bay.add_cut_edges(g, first, spec, near)
    current = mesh.geometry(g, "bay", edges)
    assert spec == handoff.network_to_mesh("delta", net, "bay", current)
    ledger = bay.crossings(spec)
    assert all(i["inside"] in ("up", "down") for i in ledger)
    assert current["edges"]["delta"] == edges["delta"]
    xy = np.column_stack(PROJ.transform(current["lon"], current["lat"]))
    facets = np.array(current["triangles"], dtype=int)
    cover = sh.polygons(xy[facets])
    full = sh.coverage_union_all(cover)
    if not full.is_valid:
        full = sh.union_all(cover)
    assert full.is_valid
    sh.prepare(full)
    return {
        "grid": g,
        "serialized": current,
        "base": first,
        "spec": spec,
        "cuts": ledger,
        "points": xy,
        "full": full,
    }


def membership(line, owner):
    from shapely.ops import substring

    if owner == "delta":
        return line, sh.LineString()
    if owner == "bay":
        return sh.LineString(), line
    pos = float(owner["at"])
    start = substring(line, 0.0, pos, normalized=True)
    end = substring(line, pos, 1.0, normalized=True)
    return (start, end) if owner["inside"] == "down" else (end, start)


def owners(join, n):
    result = ["delta" for _ in range(n)]
    for i in join["owned"]:
        assert result[i] == "delta"
        result[i] = "bay"
    for cut in join["cuts"]:
        i = cut["element"]
        assert result[i] == "delta"
        result[i] = cut
    return result


def trace(terrain, tags):
    g = survey.EXTENDED
    domain = load(INTERTIDAL / "domain.json")
    grid = load(PRISM / "geometry.json")["parts"]
    links = load(INTERTIDAL / "paths.json")["cases"]["parts"]
    paths = {}
    for key, src, cold in [
        ("depth", ATLAS / "extended.npz", domain["extended"]),
        ("ids", ATLAS / "parts.npz", grid["sha256"]),
        ("owner", FLATS / "parts-routes.npz", links["sha256"]),
    ]:
        assert sha(src) == cold
        paths[key] = np.load(src, allow_pickle=False)[key]
        assert paths[key].shape == g.size
    saved = {}
    for key, patch in terrain.items():
        x0, y0, x1, y1 = patch.bounds
        rows, cols = np.mgrid[
            max(0, int((y0 - g.south) / 60.0) - 2) : min(
                g.size[0], int((y1 - g.south) / 60.0) + 3
            ),
            max(0, int((x0 - g.west) / 60.0) - 2) : min(
                g.size[1], int((x1 - g.west) / 60.0) + 3
            ),
        ]
        x, y = DWR.transform(*g.xy(rows, cols))
        ok = sh.contains_xy(patch, x, y)
        i, j = rows[ok], cols[ok]
        finite = np.isfinite(paths["depth"][i, j])
        active = paths["ids"][i, j] >= 0
        owner = paths["owner"][i, j] >= 0
        masks = {
            "existing": active,
            "new_path": owner & ~active,
            "unattached": finite & ~owner,
            "no_depth": ~finite,
        }
        assert np.all(sum(v.astype(int) for v in masks.values()) == 1)
        saved[key] = {
            "pixels": len(i),
            "area_per_pixel_m2": 3600,
            "selected_m2": int(len(i) * 3600),
            "counts": {k: int(m.sum()) for k, m in masks.items()},
            "available_m2": int(finite.sum() * 3600),
        }
    tags["survey"] = {
        "parts": grid["sha256"],
        "bed": domain["extended"],
        "flats": links["sha256"],
    }
    return saved


def nearest(mapping, patch):
    if not mapping:
        return {"missing": "no entries"}
    distance = {k: float(patch.distance(v)) for k, v in mapping.items()}
    within = [str(k) for k, v in distance.items() if v <= 0.001]
    return {
        "touch": within,
        "near": {str(k): distance[k] for k in sorted(distance, key=distance.get)[:4]},
    }


def houses(net, terrain, verified):
    nodes = {
        u["id"]: tx(sh.Point(u["lon"], u["lat"]))
        for u in net["nodes"]
        if "lat" in u and "lon" in u
    }
    controls = {
        u["name"]: nodes[u["node"]] for u in verified["gates"] if u["node"] in nodes
    }
    pool = {}
    marker = {}
    for p in net["pools"]:
        if p.get("points"):
            pool[p["id"]] = tx(sh.MultiPoint(np.asarray(p["points"])[:, :2]))
        if p.get("lon") is not None and p.get("lat") is not None:
            marker[p["id"]] = tx(sh.Point(p["lon"], p["lat"]))
    mouth = {}
    for row in region("marsh_storage")["areas"]:
        for j, site in enumerate(row.get("units", [])):
            mouth[str(row["osm"]) + "-" + str(j)] = tx(sh.Point(site["mouth"]))
    leftovers = region("uncovered_water")
    coverage = {}
    for name, polygon in terrain.items():
        witness = []
        for sample in leftovers["uncovered"]:
            pts = sample.get("samples", [])
            if not pts:
                continue
            coordinates = np.asarray(pts)[:, :2]
            mask = sh.contains_xy(polygon, *PROJ.transform(*coordinates.T))
            if mask.any():
                witness.append(
                    {
                        k: sample.get(k)
                        for k in ("osm", "name", "area_m2", "kind", "tag", "covered")
                    }
                    | {"count": int(mask.sum()), "of": len(mask)}
                )
        coverage[name] = {
            "marsh_rows_without_units": sum(
                "units" not in r for r in region("marsh_storage")["areas"]
            ),
            "area_m2": float(polygon.area),
            "bounds_lonlat": list(tx(polygon, ORIENT).bounds),
            "points": nearest(pool, polygon),
            "markers": nearest(marker, polygon),
            "mouths": nearest(mouth, polygon),
            "gates": nearest(controls, polygon),
            "prior_uncovered": witness,
        }
    return coverage


def audit(name, net, terrain, approved, source):
    case = joint(name, net)
    current = case["spec"]
    base = owners(current, len(net["lines"]))
    touched = {}
    for i, (raw, line) in enumerate(zip(net["elements"], net["lines"], strict=True)):
        k = raw["id"]
        axis = tx(sh.LineString(line))
        filled = {}
        delta, bayline = membership(axis, base[i])
        for key, patch in terrain.items():
            a = axis.intersection(patch).length
            b = source[k].intersection(patch).length if k in source else None
            if a > 0.0 or b:
                d = delta.intersection(patch).length
                z = bayline.intersection(patch).length
                filled[key] = {
                    "model_axis_m": a,
                    "network_m": d,
                    "bay_m": z,
                    "native_axis_m": b,
                    "partition_difference_m": abs(d + z - a),
                }
        if filled:
            touched[str(k)] = {
                "up": raw["up"],
                "down": raw["down"],
                "index": i,
                "hydro": k in approved,
                "width_m": raw.get("width_m"),
                "owner": base[i],
                "lengths": filled,
            }
    intervals = {
        k: float(g.intersection(case["full"]).area) for k, g in terrain.items()
    }
    return {
        "n": len(case["grid"].x),
        "count": len(net["lines"]),
        "allocated": current,
        "cuts": case["cuts"],
        "covered_after_rounding_m2": intervals,
        "channels": touched,
        "edges": len(case["serialized"]["edges"]["delta"]),
        "configured": len(case["base"]["delta"]),
    }


def main():
    token = lock("map")
    assert not Path("ownership.json").exists()
    net, raw, verification, approved = network()
    print(verification["total"], verification["verified"], verification["independent"])
    terrain = patches()
    support = houses(net, terrain, verification)
    report = {
        "lock": token,
        "files": {
            p: sha(REGION / p)
            for p in (
                "region.toml",
                "bay.toml",
                "display_water.json",
                "marsh_storage.json",
                "uncovered_water.json",
                "pool_water.json",
                "tidal_pools.toml",
            )
        },
        "frame": {
            k: sha(RIMS / k)
            for k in ("aerial.json", "tiles.json", "channels.json", "flights.json")
        },
        "verification": verification,
        "support": support,
        "cases": {},
    }
    report["comparison"] = trace(terrain, report)
    for name in CASES:
        test = audit(name, net, terrain, approved, raw)
        report["cases"][name] = test
        print(
            name,
            test["edges"],
            test["configured"],
            len(test["cuts"]),
            len(test["channels"]),
            flush=True,
        )
    for label, stats in support.items():
        print(
            label,
            "controls",
            stats["gates"],
            "wet cells",
            report["comparison"][label]["counts"],
        )
    write("ownership", report)


if __name__ == "__main__":
    main()
