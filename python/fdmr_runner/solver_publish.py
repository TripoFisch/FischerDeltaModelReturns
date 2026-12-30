"""Publish the operated solver's water and transported EC as a viewer network."""

from __future__ import annotations

import json
import shutil
import tempfile
import time
from datetime import datetime
from pathlib import Path

import numpy as np

from fdmr_geo import along
from fdmr_plugins.transport import reach
from fdmr_runner import writer

STEP = 900


def _river_lines(region_dir, rivers):
    """Recover the built sections' extents on the line used by river_channels.build."""
    parts = {}
    for river in rivers:
        name = river["reach"]
        coords = np.asarray(json.loads((region_dir / f"{name}.json").read_text(encoding="utf-8"))["coords"])[:, :2]
        distances = np.asarray(along(coords))
        # Build stores its chainages relative to the carried stretch, which ends at the mouth.
        start = max(0., distances[-1] - river["length_m"])
        for piece in river["reaches"]:
            a, b = (start + piece["points"][k]["at_m"] for k in (0, -1))
            ends = [[float(np.interp(s, distances, coord)) for coord in coords.T] for s in (a, b)]
            line = [ends[0], *coords[(distances > a + .05) & (distances < b - .05)].tolist(), ends[1]]
            parts[("river", name, piece["to"] or river["node"])] = (line, name, river["manning"])
    return parts


def geometry(base, region_dir, grid, solver, rivers, ground):
    """Resolve transport.reach.layout indices to the IDs and coordinates the viewer uses."""
    net = grid.net
    layout = reach.layout(net)
    from fdmr_plugins.flooded.ground import raster_longitude_m

    original_nodes = {n["id"]: n for n in base["nodes"]}
    original_channels = {e["id"]: (e, line) for e, line in zip(base["elements"], base["lines"], strict=True)}
    original_pools = {p["id"].lower(): p for p in base.get("pools", [])}
    river_parts = _river_lines(region_dir, rivers)
    next_node = max(original_nodes) + 1
    next_channel = max(original_channels) + 1
    nodes = []
    for nid in grid.node_ids:
        if nid in original_nodes:
            node = dict(original_nodes[nid])
            if node.get("kind") == "stage_boundary" or any(r["node"] == nid for r in rivers):
                node.pop("kind", None)
        elif isinstance(nid, tuple) and nid[0] == "river":
            node = {"id": next_node, "name": " ".join(map(str, nid[1:]))}
            next_node += 1
        else:
            raise ValueError(f"no mapped solver node {nid}")
        nodes.append(node)

    for i, nid in enumerate(grid.node_ids):
        if isinstance(nid, tuple) and len(nid) == 2 and nid[0] == "river":
            nodes[i]["kind"] = "flow_boundary"
    for at in layout.sea:
        nodes[at]["kind"] = "stage_boundary"

    elements, lines = [], []
    for i, (cid, up, down, length) in enumerate(zip(grid.channel_ids, layout.up, layout.down, layout.length, strict=True)):
        if cid in original_channels:
            element, line = original_channels[cid]
        else:
            line, river, manning = river_parts[cid]
            element = {"id": next_channel, "name": river, "river": river,
                       "manning": manning, "dispersion_m": float(net.dispersion[i])}
            next_channel += 1
            for n, xy in ((up, line[0]), (down, line[-1])):
                if "lon" not in nodes[n]:
                    nodes[n]["lon"], nodes[n]["lat"] = xy
        elements.append({**element, "up": nodes[up]["id"], "down": nodes[down]["id"], "start_m": 0., "end_m": length})
        lines.append(line)

    pools = [{**original_pools[name.lower()], "nodes": []} for name in grid.pool_names]
    if solver.flooded_names != [name for name, block in ground]:
        raise ValueError("ground areas differ from the solver network")
    for (name, block), basin in zip(ground, net.basins, strict=True):
        cells = np.flatnonzero(np.isfinite(block.bed))
        if len(cells) != basin.cells:
            raise ValueError(f"{name}: solver cells differ from mapped ground")
        longitude_m = raster_longitude_m(region_dir, name, block)
        points = [block.where(int(cell), longitude_m=longitude_m) for cell in cells]
        for cell, (lon, lat) in zip(cells, points):
            pools.append({"id": f"{name}:{cell}", "lon": lon, "lat": lat, "points": [[lon, lat]], "nodes": [],
                          "area_m2": block.dx ** 2, "bottom_m": block.bed[cell], "floodplain_cell": True})
        for a, b in zip(basin.face_a, basin.face_b, strict=True):
            ax, ay = points[a]
            bx, by = points[b]
            nodes.append({"id": next_node, "lon": (ax + bx) / 2, "lat": (ay + by) / 2})
            next_node += 1
    links = []
    for pool, node in zip(layout.link_pool, layout.link_node, strict=True):
        nid = nodes[node]["id"]
        pools[pool]["nodes"].append(nid)
        links.append({"pool": pools[pool]["id"], "node": nid})
    return {"reach": base["reach"], "network": True, "dims": 1, "nodes": nodes, "elements": elements,
            "lines": lines, "pools": pools, "links": links, "gates": base.get("gates", []),
            "exports": base.get("exports", [])}


def window(reference, result):
    """Return the common UTC quarters, their water and EC records, and their certainty."""
    axis = reference["time"]
    ref_start = int(datetime.fromisoformat(axis["start"]).timestamp())
    if axis["step_s"] != STEP or ref_start % STEP:
        raise ValueError("reference reach does not publish on UTC quarters")
    water = result.water
    ref_end = ref_start + len(reference["certainty"]) * STEP
    first = max(ref_start, int(np.ceil(water.t0 / STEP)) * STEP)
    last = min(ref_end - STEP, water.t0 + (water.records - 1) * water.dt)
    times = np.arange(first, int(last) + 1, STEP, dtype=np.int64)
    if not len(times):
        raise ValueError("reference and solver have no common records")
    water_rows = np.rint((times - water.t0) / water.dt).astype(int)
    quality_times = np.asarray(result.times)
    quality_rows = np.searchsorted(quality_times, times)
    if (np.any(water.t0 + water_rows * water.dt != times) or np.any(quality_rows >= len(quality_times))
            or np.any(quality_times[quality_rows] != times)):
        raise ValueError("solver water and transport must have a sample on every published UTC quarter")
    offset = (first - ref_start) // STEP
    return times, water_rows, quality_rows, reference["certainty"][offset:offset + len(times)]


def _write_json(path, value):
    path.write_text(json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


def publish(cfg, region_dir, run_dir, reference_reach, result, net, rivers, ground, out_root, *, native_inflow=None) -> Path:
    """Build a fresh version from the solver, then atomically point latest at it."""
    from .lock import held

    rid = cfg["reach"]
    reference = json.loads((reference_reach / "reach.json").read_text(encoding="utf-8"))
    if reference["id"] != rid:
        raise ValueError(f"expected reference reach {rid}, got {reference['id']}")
    base = json.loads((reference_reach / "geometry" / f"{rid}.json").read_text(encoding="utf-8"))
    grid = result.grid
    geo = geometry(base, region_dir, grid, net, rivers, ground)
    times, water_rows, ec_rows, certainty = window(reference, result)
    export_names = {name.lower() for name in cfg.get("exports", {})}
    exports = [name.lower() in export_names for name in grid.qext_names]
    days = list(dict.fromkeys(writer.utc(t, "%Y-%m-%d") for t in times))
    start = writer.utc(times[0])
    layers = getattr(result, "quality", {}) or {}
    maths = {"flow": "saint-venant-preissmann", "salinity": "network-advection-dispersion"}
    omit = []
    if "temperature" in layers:
        maths["temperature"] = "operated-surface-heat"
    else:
        omit.extend(["weather ", "inflow temperature"])
    if "ssc" in layers:
        maths["sediment"] = "operated-fine-bed"
    else:
        omit.append("inflow sediment")
    assumptions = [a for a in reference.get("assumptions", []) if a.get("input") not in ("flows", "salinity")
                   and not a.get("input", "").startswith(tuple(omit))]
    heat_check = result.checks.get("operated_quality", {}).get("temperature", {})
    if "temperature" in layers and heat_check.get("weather_extension") == "equal_flux_weekly_cycle":
        assumptions.append({"input": "weather for experimental temperature",
                            "how": "No forecast available. The model averages heat flux from the last 25 hours "
                                   "of weather and a second estimate from the previous week by time of day."})
    if layers:
        assumptions.append({"input": "experimental channel water quality",
                            "how": "Each extra layer starts at its mean incoming concentration or temperature. "
                                   "Channels exchange heat with the air or mud with an initially bare bed. "
                                   "Pools and flooded areas transport these properties without local exchange. "
                                   "Historical comparisons are preliminary. Issued accuracy remains unverified."})
    assumptions.extend([{"input": "flows", "how": "Our Saint-Venant solver from the reference run's starting water, with operated gates."},
                        {"input": "salinity", "how": "Our network transport carries EC on the solver's water. Salinity is PSS-78 from EC."}])
    for source, report in result.checks.get("salt_supply", {}).items():
        if "observed" in report:
            assumptions.append({"input": "starting river conductivity",
                                "how": f"The {source} input stayed flat for at least 25 hours. "
                                       f"After issue the model uses the 25-hour mean at {report['site']} "
                                       "as an estimate of incoming conductivity."})
    if start_info := result.checks.get("salt_start"):
        active = []
        for gauge in start_info["gauges"]:
            if "difference" not in gauge:
                continue
            names = [gauge["site"], *(m["site"] for m in gauge.get("confirm", []))]
            note = " + ".join(names)
            if "window_end" in gauge:
                hours = (start_info["issue"] - gauge["window_end"]) // 3600
                note += f" (window ends {hours} h before issue)"
            active.append(note)
        stations = ", ".join(active) if active else "none with enough usable readings"
        assumptions.append({"input": "starting conductivity",
                            "how": "One local adjustment from 25 hours of readings at " + stations
                                   + ". The solver carries the salt forward after that."})
        if any("tidal_lengths_m" in g for g in start_info["gauges"]):
            assumptions.append({"input": "marsh branches",
                                "how": "The preceding tide sets mixing separately in each connected tidal branch."})
        if any("mix_length" in g for g in start_info["gauges"]):
            assumptions.append({"input": "marsh mixing",
                                "how": "The starting salt adjustment fades along two channels feeding the marsh. "
                                       "The preceding tide sets the mixing length in the western approach."})
        if any("return_volume_m3" in g for g in start_info["gauges"]):
            assumptions.append({"input": "marsh return flow",
                                "how": "When the tide reverses, part of the water that left the marsh can "
                                       "return. The preceding tide sets the volume held in the approach."})
    if split := result.checks.get("salt_split"):
        assumptions.append({"input": "conductivity at the split",
                            "how": f"When both outlets draw, water from channel {split['tributary']} "
                                   f"preferentially enters channel {split['preferred']}. Total flow and salt are conserved."})
    for river in rivers:
        assumptions.extend({"input": river["reach"], "how": s} for s in river.get("assumptions", []))
    for name, block in ground:
        assumptions.extend({"input": name, "how": s} for s in block.assumptions)
    entry = {"id": rid, "kind": "1d-tidal-network", "dims": 1, "network": True, "layers": 1,
             "elements": len(geo["elements"]), "fields": ["flow_up", "flow_down", "area", "level"], "quality_fields": ["ec", "salinity", *layers],
             "time": {"start": start, "step_s": STEP, "days": days}, "now": reference["now"], "certainty": certainty,
             "flow_source": f"our Saint-Venant solver beside reference run {run_dir.name}",
             "maths_chosen": maths,
             "transport_checks": result.checks, "assumptions": assumptions}
    if native_inflow:
        entry["native_inflow"] = native_inflow
        assumptions.append({"input": native_inflow,
                            "how": "The carried river ran dry. This run keeps the original boundary inflow "
                                   "and the separate upstream river reach for the full window."})
    banks = sum(bool(e.get("bank")) for e in geo["elements"])
    if banks:
        entry["banks"] = banks

    out_root.mkdir(parents=True, exist_ok=True)
    stamp = writer.folder_name(datetime.fromisoformat(reference["now"]).timestamp())
    with held(out_root / ".publish.lock"), tempfile.TemporaryDirectory(dir=out_root, prefix=".staging-") as tmp:
        stage = Path(tmp)
        (stage / "geometry").mkdir()
        _write_json(stage / "geometry" / f"{rid}.json", geo)
        reach.write(grid.net, result.water, stage / rid, grid.qext_at, grid.qext_pool, exports, STEP, rid,
                    records=water_rows, quality=(ec_rows, result.channel_ec, result.pool_ec, result.basin_ec),
                    tracers=layers, level=result.channel_level[ec_rows], write_geometry=False)
        if "ssc" in layers and layers["ssc"].samples:
            # Measurement experiment only. Existing map fields and forecast ledger keep channel means.
            mud = layers["ssc"]
            entry["sediment_diagnostic"] = f"{rid}/sediment-pairs.json"
            _write_json(stage / rid / "sediment-pairs.json", {
                "schema": 1, "issue": reference["now"], "start": start, "step_s": STEP,
                "unit": mud.unit, "method": "linear between cell centres, constant to end faces",
                "stations": [{"site": p.site, "source": p.source, "observed_parameter": p.parameter,
                              "channel": p.channel, "distance_m": p.distance_m,
                              "point": p.values[ec_rows].tolist(),
                              "mean": mud.channels[ec_rows, p.column].tolist()} for p in mud.samples]})
        _write_json(stage / "reach.json", entry)
        dest = out_root / stamp
        if dest.exists():
            dest = out_root / f"{stamp}-{time.time_ns()}"
        stage.rename(dest)
        try:
            writer.swap_link(out_root, dest.name)
        except OSError:
            shutil.rmtree(dest)
            raise
        writer.prune_folders(out_root, 3, dest.name)
    return dest
