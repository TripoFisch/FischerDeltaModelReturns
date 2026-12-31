"""Publish a region's flow field for the last N days and the next M (docs/format.md).

    python -m fdmr_runner.publish REGION_DIR STORE_FILE OUT_DIR [--days 14] [--ahead 14] [--keep 3]

Writes OUT_DIR/<cycle>/ with index.json, geometry/<reach>.json and
<reach>/<YYYY-MM-DD>.fdf, built in a folder of its own and renamed into place
whole, then points OUT_DIR/current at it in one step, so a reader never sees
half a cycle (a cycle published again with the same "now" is <cycle>.r2). Older cycles beyond the newest
`--keep` are removed; a browser still reading one has had an hour to finish.

After now, each main gauge follows its river forecast (fdmr_runner.forecast);
a dam release with no forecast follows its reservoir's release rule where the
region gives one (fdmr_runner.releases); a gauge with neither is held at its
last value. Every step carries the reach's
certainty: 1 to the end of the solid forecast, then falling to the floor at the
end (specification 8.2).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import fdmr_geo
from fdmr_adapters import swot
import fdmr_py
from fdmr_adapters.usgs import SOURCE, UsgsAdapter
from fdmr_plugins.river_routing import form, model
from fdmr_plugins.river_routing import fields as _fields
from fdmr_plugins.river_routing.centreline import Centreline
from fdmr_plugins.river_routing.fields import (  # noqa: F401  (the river maths, named here for the runner's callers)
    ELDER_LATERAL, POWER_LAW, WIDE_CHANNEL, channel_method, dispersion_field, element_fickian,
    element_widths, lateral_field, shape_at,
)
from fdmr_plugins.river_routing.wave import regular
from fdmr_store import Store

from . import forecast
from .region import load_region
from .river_handoffs import downstream_order, routed_changes, tributary_inflows

from . import writer

STEP = 900  # s: the published time step, 15 minutes (docs/format.md)
STALE_REACH_S = 13 * 3600  # a linked reach (the Delta, the Bay) older than this, two missed 6-hourly runs, is reported (FDMR's choice)
DAY = 86_400
BLEND_S = DAY  # the gap between forecast and measurement at now closes over a day


def utc(t: float, fmt: str = writer.TIME_FMT) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime(fmt)


def stamp(t: str) -> int:
    """A published time ("2026-11-26T17:45Z") as UTC seconds."""
    return int(datetime.strptime(t, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())


DRAWN_TO_WITHIN_M = 1000.0  # a reach's `drawn_to` point must lie this close to its line (FDMR's choice: a node of another model's grid beside the river)


def drawn_elements(line: Centreline, elements: list[model.Element], drawn_to: list[float] | None) -> int:
    """How many of a river reach's elements, from its top, are published and
    drawn (#187): all of them, or, where the region gives the reach a
    `drawn_to` point (region.toml), those down to the element holding the
    line's point nearest it. A reach routed on to a gauge that lies below
    the place it hands its water over (another model's inflow junction,
    above the gauge whose flow that model takes) stops there, so the water
    the next reach carries is not drawn twice; its parcels leave the last
    element there and are handed over."""
    if not drawn_to:
        return len(elements)
    from fdmr_plugins.river_routing.centreline import nearest

    s, off = nearest(line, drawn_to[0], drawn_to[1])
    if off > DRAWN_TO_WITHIN_M:
        raise ValueError(f"drawn_to {drawn_to} is {off:.0f} m from the reach's line")
    return next((i + 1 for i, e in enumerate(elements) if s < e.end), len(elements))


def element_lines(line: Centreline, elements: list[model.Element], max_points: int = 16) -> list[list[list[float]]]:
    """A short polyline per element, for drawing: its ends and up to `max_points` points between."""
    out = []
    for e in elements:
        inside = [i for i, s in enumerate(line.chainage) if e.start < s < e.end]
        if len(inside) > max_points:
            k = len(inside) / max_points
            inside = [inside[int(j * k)] for j in range(max_points)]
        pts = [line.point_at(e.start), *(line.coords[i] for i in inside), line.point_at(e.end)]
        out.append([[round(x, 6), round(y, 6)] for x, y in pts])
    return out


def register_river_paths(region_dir: Path, reach: str, lines: list[list[list[float]]]) -> None:
    """Tie the published polyline to mapped channels and model junctions.

    An inflow can cut through the last routed element. Keep its field and
    chainage intact. Apply only reviewed vertices before join_at
    computes the handoff on the receiving reach. Never infer a connection
    by looking for nearby water.
    """
    import hashlib
    import math

    def valid(points):
        return all(math.isfinite(x) and -180 <= x <= 180 and math.isfinite(y) and -90 <= y <= 90 for x, y in points)

    path = region_dir / "river_paths.json"
    if not path.is_file():
        return
    data = json.loads(path.read_bytes())
    if data.get("schema") != 1:
        raise ValueError(f"unsupported river paths in {path}")
    for side, patch in data["reaches"].get(reach, {}).items():
        if side not in ("start", "end"):
            raise ValueError(f"{reach}: unknown river end {side}")
        segment = lines[0 if side == "start" else -1]
        old, new = patch["original"], patch["replacement"]
        part = slice(0, len(old)) if side == "start" else slice(-len(old), None)
        if not old or len(old) >= len(segment) or segment[part] != old:
            raise ValueError(f"{reach}: recheck {side} registration against the changed river")
        if not new or not valid(new):
            raise ValueError(f"{reach}: invalid {side} coordinates")
        segment[part] = new

    # Interior bends are keyed by the routed element, never by proximity.
    # An edit to grid spacing or the original line invalidates the fit.
    course = data.get("courses", {}).get(reach)
    if course:
        digest = hashlib.sha256(json.dumps(lines, separators=(",", ":")).encode()).hexdigest()
        if digest != course["source_sha256"]:
            raise ValueError(f"{reach}: recheck course registration against the changed river")
        start, end = lines[0][0], lines[-1][-1]
        for key, path_points in course["segments"].items():
            i = int(key)
            if not 0 <= i < len(lines) or len(path_points) < 2 or not valid(path_points):
                raise ValueError(f"{reach}: invalid registered segment {key}")
            lines[i] = path_points
        if lines[0][0] != start or lines[-1][-1] != end or any(a[-1] != b[0] for a, b in zip(lines, lines[1:])):
            raise ValueError(f"{reach}: disconnected course registration")







def bridged(values) -> tuple[list[float] | None, int]:
    """A series with its gaps (None) bridged in a straight line between
    readings and held at the ends, and how many steps were gaps; (None, n)
    with no reading at all. A hindcast's window can start before the first
    reading (27 Nov 2026)."""
    import numpy as np

    vals = [None if v is None else float(v) for v in values]
    known = [i for i, v in enumerate(vals) if v is not None]
    if not known:
        return None, len(vals)
    if len(known) == len(vals):
        return vals, 0
    filled = np.interp(np.arange(len(vals)), known, [vals[i] for i in known])
    return [float(v) for v in filled], len(vals) - len(known)


def storage_field(store: Store, cfg: dict | None, field, t0: int, now: int, n: int, i_now: int, hindcast: bool,
                  assumed: list[dict]):
    """The dead-zone storage ratio for every element and step where the reach
    has groyne fields (issue #27; fdmr_plugins.river_routing.storage): the
    place's beta and velocity head at its gauge's discharge, measured, then
    Rijkswaterstaat's forecast where it has one, then held. None elsewhere."""
    if not cfg:
        return None
    from fdmr_plugins.river_routing import storage

    vals = store.values(cfg["source"], cfg["site"], "discharge", t0, now + STEP)
    if not vals:
        assumed.append({"input": f"{cfg['source']} {cfg['site']} discharge (groyne fields)", "how": "no reading: no storage"})
        return None
    measured = regular([(v.t, v.value) for v in vals], t0, STEP, i_now + 1)
    # The gauge's own forecast, where its source's adapter gives one (forecast.river_forecast, #180).
    fc, who = forecast.river_forecast(store, cfg, cfg["site"], t0, STEP, n, now, now + 29 * DAY, hindcast)
    q, _ = forecast.extend(measured, fc, i_now, n, BLEND_S // STEP)
    assumed.append({"input": f"{cfg['source']} {cfg['site']} discharge (groyne fields)",
                    "how": f"{who}, joined over a day, then held" if fc is not None else "held at its last value",
                    "last_reading": min(vals[-1].t, now)})
    qs, gaps = bridged(q)
    if qs is None:
        return None
    if gaps:
        assumed.append({"input": f"{cfg['source']} {cfg['site']} discharge (groyne fields)",
                        "how": f"{gaps} of {len(qs)} steps without a reading: bridged between readings, held at the ends"})
    m = len(field.elements)
    return [[storage.ratio(cfg, qs[i])] * m for i in range(field.steps)]




def segment_slopes(gauges, chainage, store, datums, t0, now, bed_slope: float | None = None) -> list[float]:
    """The friction slope between each pair of consecutive main gauges
    (fdmr_plugins.river_routing.fields.segment_slopes), from the gauges'
    water surfaces in the store: (datum + median gauge height) for a USGS
    gauge, or the water level itself where an agency reports it against the
    region's datum (Rijkswaterstaat's, in m NAP)."""
    def surface(g):
        on_datum = forecast.level_on_datum(g.source)  # the source's levels are against the datum already (#180)
        if on_datum:
            wl = [v.value for v in store.values(g.source, g.site, on_datum, t0, now + STEP, present=True)]
            return sorted(wl)[len(wl) // 2] if wl else None
        d = datums.get(g.site)
        if d is None:
            return None
        gh = [v.value for v in store.values(SOURCE, g.site, "gage_height", t0, now + STEP, present=True)]
        return d + sorted(gh)[len(gh) // 2] if gh else None
    return _fields.segment_slopes(gauges, chainage, surface, bed_slope)


def fit_shapes(gauges, chainage, store: Store, method: str = POWER_LAW) -> dict:
    """Each gauge's channel shape (fdmr_plugins.river_routing.fields.fit_shapes),
    from the field measurements USGS publishes, as the store holds them."""
    return _fields.fit_shapes(gauges, chainage, lambda site: store.channel_measurements(SOURCE, site), method)


def river_chain(region_dir: Path, reach: str):
    """The reach's release and main gauges, upstream to downstream, and their chainage (m)."""
    region = load_region(region_dir)
    geo = json.loads((region_dir / f"{reach}.json").read_text(encoding="utf-8"))
    gauges = [g for g in region.gauges_for(reach) if g.role in ("release", "main")]
    # The release gauge is at 0 unless the reach starts higher, at its dam.
    return gauges, {gauges[0].site: 0.0, **geo["gauges_m"]}




def corrections(calibration: dict | None, reach: str, gauges) -> tuple[list[float], list[float]]:
    """Wave scale and water factor for each segment between consecutive gauges (1 where uncalibrated)."""
    segs = {}
    for r in (calibration or {}).get("reaches", []):
        if r["reach"] == reach:
            segs = {(s["up"], s["down"]): s for s in r["segments"]}
    pairs = [segs.get((a.site, b.site), {}) for a, b in zip(gauges, gauges[1:])]
    return [p.get("wave_scale", 1.0) for p in pairs], [p.get("water_factor", 1.0) for p in pairs]


def _omit_station_samples(checks: object) -> None:
    """The solver stores this same summary in reach.json and shadow.json."""
    quality = checks.get("operated_quality") if isinstance(checks, dict) else None
    mud = quality.get("ssc") if isinstance(quality, dict) else None
    if isinstance(mud, dict):
        mud.pop("point_samples", None)


def _cycle_entry(src: Path) -> dict:
    """Read a fresh copy. Keep point comparisons in the private solver folder."""
    entry = json.loads((src / "reach.json").read_text(encoding="utf-8"))
    entry.pop("sediment_diagnostic", None)
    _omit_station_samples(entry.get("transport_checks"))
    return entry


def _link_reach_files(src: Path, target: Path) -> None:
    """Use one public boundary for default, alternative and older cached reaches."""
    src = src.resolve()
    for f in src.rglob("*"):
        if not f.is_file() or f.name in ("reach.json", "sediment-pairs.json") or f.name.endswith(".tmp"):
            continue
        dest = target / f.relative_to(src)
        if f.name == "shadow.json":
            # This optional report can be replaced concurrently. Read once and
            # publish a separate, filtered copy. Never mutate a hard link.
            try:
                shadow = json.loads(f.read_bytes())
                if isinstance(shadow, dict):
                    _omit_station_samples(shadow.get("transport"))
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    _write(dest, shadow)
            except (FileNotFoundError, ValueError):
                # A missing or malformed comparison must not lose the water.
                continue
        else:
            _link(f, dest)


def add_reach(cdir: Path, src: Path, index: dict) -> None:
    """Add a reach published on its own schedule (such as the Delta's DSM2 run,
    every 6 hours) to this cycle: its files hard-linked in, its entry, with its
    own time axis, added to the index (format 1.1)."""
    src = src.resolve()
    entry = _cycle_entry(src)
    _link_reach_files(src, cdir)
    index["reaches"].append(entry)


def _link(f: Path, dest: Path) -> None:
    """`f` hard-linked at `dest`, replacing what is there whole, never in place."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and os.path.samefile(f, dest):
        return
    tmp = dest.with_name(dest.name + ".tmp")
    if tmp.exists():
        tmp.unlink()
    os.link(f, tmp)
    os.replace(tmp, dest)  # a newer run replaces the file whole, never in place


def _write(path: Path, data: dict) -> None:
    """A cycle's JSON file, written beside and renamed into place: a version's
    folder hard-links its default's files, so writing one in place would
    change both (#172)."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    os.replace(tmp, path)


def derived(region_dir: Path, cdir: Path, index: dict, store: Store, problems: list[dict]) -> None:
    """What follows from a cycle's water, written beside its index and named
    in it: what is drawn over the water (X2, the stations' readings against
    the model; fdmr_runner.overlays), the sturgeon forecast
    (fdmr_plugins.biology.fishing, #19), the bloom forecast
    (fdmr_plugins.biology.blooms, #28) and the water against its flood stages
    (fdmr_runner.flood, #48). Each is the region's where it is set up for it.
    One that fails is a problem, and the water is published whatever happens to it."""
    from fdmr_plugins import biology

    from . import flood, overlays

    def ov():
        return overlays.build(region_dir, cdir, index, store, int(time.time()))

    def fl():
        out = flood.build(region_dir, cdir, index, store, int(time.time()))
        if out is not None and "land" in out:
            tmp = cdir / (out["land"]["file"] + ".tmp")
            shutil.copyfile(Path(region_dir) / out["land"]["file"], tmp)
            os.replace(tmp, cdir / out["land"]["file"])
        return out

    for key, step, make in (("overlays", "overlays", ov),
                            ("fishing", "fishing forecast", lambda: biology.fishing_forecast(region_dir, cdir, index)),
                            ("blooms", "bloom forecast", lambda: biology.bloom_forecast(region_dir, cdir, index)),
                            ("flood", "flood stages", fl)):
        try:
            out = make()
            if out is not None:
                _write(cdir / f"{key}.json", out)
                index[key] = f"{key}.json"
        except Exception as e:  # noqa: BLE001  the water is published whatever happens to what follows from it
            print(f"{step} FAILED {e}", flush=True)
            problems.append({"step": step, "error": str(e)[:300]})


# --- Model versions side by side (#172) ------------------------------------------------------


def version_layers(entry: dict) -> list[str]:
    """What a reach entry publishes, for a version's description: its fields
    and its quality fields, the place's own (`bed_fields`) left out."""
    bed = set(entry.get("bed_fields", []))
    return [f for f in [*entry.get("fields", []), *entry.get("quality_fields", [])] if f not in bed]


def _return_crossings(folder: Path, declaration: dict, net: dict, mesh: dict, join: dict) -> None:
    """Set the return side on this cycle's geometry only. The source files
    can be hard-linked into a different cycle or model version."""
    if not declaration.get("reciprocal"):
        return
    from .handoff import return_edges

    edges = return_edges(net, mesh, join, declaration["expected_channels"])
    mesh["edges"].pop(join["from"], None)
    if edges:
        mesh["edges"][join["from"]] = edges
    path = folder / "geometry" / (join["to"] + ".json")
    temp = path.with_suffix(".pending")
    temp.write_text(json.dumps(mesh, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    os.replace(temp, path)


def version_handoffs(region, folder: Path, index: dict, replaced: set[str]) -> None:
    """Recompute joins and validate the actual geometry pair in every version."""
    from .handoff import mesh_to_mesh, network_to_mesh

    entries = {r["id"]: r for r in index["reaches"]}

    def geometry(reach):
        return json.loads((folder / "geometry" / f"{reach}.json").read_text(encoding="utf-8"))

    for declaration in region.handoffs:
        a, b = declaration["from"], declaration["to"]
        if entries.get(a, {}).get("dims") != 2 or entries.get(b, {}).get("dims") != 2:
            continue
        checked = mesh_to_mesh(a, geometry(a), b, geometry(b))
        if checked is None:
            raise ValueError(f"declared mesh handoff {a} to {b} has no reciprocal seam edges")
        joins = [j for j in index.get("handoffs", []) if not (j["from"] == a and j["to"] == b)]
        joins.append(checked)
        index["handoffs"] = joins

    for k, join in enumerate(index.get("handoffs", [])):
        a, b = join["from"], join["to"]
        if not ({a, b} & replaced):
            continue
        if entries[a].get("network") and entries[b].get("dims") == 2:
            from .handoff import network_problem

            # An inherited index may contain a join without a current declaration.
            # Recompute it normally; enforce named mouths whenever declared.
            declaration = next((h for h in region.handoffs if h["from"] == a and h["to"] == b), {})
            expected = {"expected_channels": declaration["expected_channels"]} if "expected_channels" in declaration else {}
            net, sea = geometry(a), geometry(b)
            checked = network_to_mesh(a, net, b, sea, **expected)
            _return_crossings(folder, declaration, net, sea, checked)
            index["handoffs"][k] = checked
            if problem := network_problem(checked):
                index.setdefault("problems", []).append(problem)
                index["status"] = "degraded"
        elif b in replaced and "node" in join:
            decl = next(h for h in region.handoffs if h["from"] == a and h["to"] == b and h.get("node") == join["node"])
            geo = geometry(b)
            hidden, missing = channel_places(geo, decl.get("drawn_by_from", []))
            if missing:
                raise ValueError(f"handoff {a} to {b}: no channels {missing}")
            # The routed river already draws these reaches; keep its mouth handoff.
            hidden += [i for i, e in enumerate(geo["elements"]) if e.get("river") == a]
            if hidden:
                join["hidden"] = sorted(set(hidden))
            else:
                join.pop("hidden", None)


def _version_series(vid, own):
    """A trial with a different river boundary is a separate forecast series."""
    native = sorted(e["native_inflow"] for e in own if e.get("native_inflow"))
    return f"live:{vid}" + ("-native-" + "-".join(native) if native else "")


def publish_versions(region, region_dir: Path, cdir: Path, index: dict, given: dict[str, list[Path]], store: Store,
                     problems: list[dict], ledger_path: Path | None = None, *,
                     version_currents: bool = False) -> None:
    """Every model version the region declares (region.toml [versions]) beside
    the default one, which is this cycle as built (docs/format.md, "Model
    versions"). Each other version is a whole cycle in `versions/<id>/`: the
    default's files hard-linked in, less the reaches it publishes itself
    (`given`, each a folder with reach.json as a linked reach's), which come
    from its own folders; then what follows from its water is made again
    from its own (`derived`), and its predictions are kept in the ledger as
    their own kind, `live:<id>`, for its own reaches only. The index of each,
    the default's included, then lists them all (`versions`). A version
    whose reach is missing, or was not made from the same run as the
    default's (its `now`), is left out and is a problem of the cycle."""
    decl = region.versions
    default = decl["default"]
    for vid in given:
        if vid not in decl["versions"] or vid == default:
            problems.append({"step": f"version {vid}", "error": "not one of the region's other versions ([versions])"})
    by_id = {r["id"]: r for r in index["reaches"]}
    listed: list[dict] = []
    made: dict[str, tuple[Path, dict, set[str]]] = {}
    velocity_only: dict[str, set[str]] = {}
    for vid in decl["versions"]:
        if vid == default:
            continue
        vdir = cdir / "versions" / vid
        try:
            if not given.get(vid):
                raise ValueError("none of its reaches was given this cycle")
            own: list[dict] = []
            sources = [src.resolve() for src in given[vid]]
            for src in sources:
                if not (src / "reach.json").exists():
                    raise ValueError(f"not published: no reach.json in {src}")
                e = _cycle_entry(src)
                base = by_id.get(e["id"])
                if base is None:
                    raise ValueError(f"its reach {e['id']} is not in this cycle")
                if e.get("now") != base.get("now"):
                    raise ValueError(f"its {e['id']} is from {e.get('now')}, the default's from {base.get('now')}")
                own.append(e)
            mine = {e["id"] for e in own}
            if len(mine) != len(own):
                raise ValueError("duplicate version provider")
            # Canals depend on what the replaced network actually exported.
            # Build them before linking the remaining shared files or scoring.
            from . import version_canals

            provider = version_canals.dependency(region, index, mine)
            if provider is not None:
                from tempfile import TemporaryDirectory

                donor = next(src for src, e in zip(sources, own, strict=True) if e["id"] == provider)
                with TemporaryDirectory(dir=cdir.parent) as tmp:
                    fresh = version_canals.derive(region_dir, donor, Path(tmp), index, vid, provider)
                    own.append(_cycle_entry(fresh))
                    mine.add(own[-1]["id"])
                    _link_reach_files(fresh, vdir)
            # The default's files, all but its index, the other versions and the reaches this one makes itself.
            for f in cdir.rglob("*"):
                rel = f.relative_to(cdir)
                if (not f.is_file() or rel.parts[0] == "versions" or rel == Path("index.json") or f.name.endswith(".tmp")
                        or rel.parts[0] in mine or (rel.parts[0] == "geometry" and f.stem in mine)):
                    continue
                _link(f, vdir / rel)
            for src in sources:
                _link_reach_files(src, vdir)
            vindex = json.loads(json.dumps(index))
            vproblems = list(problems)  # the cycle's own, so far
            chosen = {r["id"]: r.get("maths") for r in region.reaches}
            from fdmr_plugins import registry

            for e in own:
                over = e.pop("maths_chosen", None)
                rec = registry.record(e["kind"], {**(chosen.get(e["id"]) or {}), **(over or {})})
                e["maths"] = {p: m for p, m in rec.items() if p in by_id[e["id"]].get("maths", rec) or p in (over or {})}
                if (over or {}).get("sediment") == "operated-fine-bed":
                    # Suspended concentration alone cannot drive particle-bound pollutants.
                    e["maths"].pop("bound-pollutant", None)
                available = set(e.get("fields", []) + e.get("quality_fields", []))
                for part, field in (("temperature", "temperature"), ("sediment", "ssc"),
                                    ("bound-pollutant", "ssc"), ("well-mixed-check", "ri_e")):
                    if field not in available:
                        e["maths"].pop(part, None)
                vproblems += [{"step": f"{e['id']} {p['step']}", "error": p["error"]} for p in e.get("problems", [])]
            vindex["reaches"] = [next((e for e in own if e["id"] == r["id"]), r) for r in vindex["reaches"]]
            version_handoffs(region, vdir, vindex, mine)
            # The regular ledger records only the version's original predictors.
            # A partial, currents-only dependency belongs in the field catalogue.
            if version_currents:
                from . import version_exchange

                velocity_only[vid] = version_exchange.derive(region, cdir, index, vdir, vindex, mine)
            derived(region_dir, vdir, vindex, store, vproblems)
            if ledger_path is not None:
                try:
                    from . import ledger

                    db = ledger.connect(ledger_path)
                    try:
                        vindex["version"] = vid  # its record of how it was made says which version it is
                        kind = _version_series(vid, own)
                        kept = ledger.record_issued(db, region_dir, vdir, vindex, store, kind=kind, only=mine)
                        if kept:
                            # A variant's cadence may initially differ. Keep its
                            # actual default counterpart at the identical issue.
                            ledger.record_issued(db, region_dir, cdir, index, store)
                    finally:
                        db.close()
                    print(f"ledger: kept {kept} values of version {vid}", flush=True)
                except Exception as e:  # noqa: BLE001  a record; the version is published whatever happens to it
                    vproblems.append({"step": "prediction ledger", "error": str(e)[:300]})
            if vproblems:
                vindex["problems"], vindex["status"] = vproblems, "degraded"
            made[vid] = (vdir, vindex, mine | velocity_only.get(vid, set()))
        except Exception as e:  # noqa: BLE001  the default is published whatever happens to another version
            print(f"version {vid}: left out: {e}", flush=True)
            problems.append({"step": f"version {vid} (left out of this cycle)", "error": str(e)[:300]})
            shutil.rmtree(vdir, ignore_errors=True)
            if version_currents:
                # A requested coupled publication is indivisible. Leave the old
                # issue available, without installing a reference-only fallback.
                raise
    # The default's own reaches are those another version publishes in their place.
    replaced = set().union(*(m for _, _, m in made.values()))
    velocity_only[default] = set().union(*velocity_only.values())
    for vid, (_, _, own_ids) in made.items():
        # A full replacement by any version takes precedence in the default.
        velocity_only[default] -= own_ids - velocity_only.get(vid, set())
    for vid, v in decl["versions"].items():
        if vid != default and vid not in made:
            continue
        reaches, own_ids = (made[vid][1]["reaches"], made[vid][2]) if vid in made else (index["reaches"], replaced)
        name, about = v["name"], v["about"]
        for r in reaches:
            if r["id"] in own_ids and (native := r.get("native_inflow")):
                name += f" · {native.capitalize()} boundary inflow"
                about = (f"The expanded {native.capitalize()} channel ran dry. The trial solver and EC transport "
                         "were rerun for the full window with the original inflow at the junction. "
                         "The upstream river stays separate.")
        kind = _version_series(vid, [r for r in reaches if r["id"] in own_ids])
        if velocity_only.get(vid) and vid != default:
            about += (" Forecast currents downstream follow the change in network flow. "
                      "Downstream water levels and water quality still use the reference forecast.")
        listed.append({"id": vid, "name": name, "about": about,
                       **({"ledger_kind": kind} if vid != default and kind != f"live:{vid}" else {}),
                       "path": "" if vid == default else f"versions/{vid}/",
                       **({"release": index["release"]} if index.get("release") else {}),
                       "model_version": index.get("model_version"),
                       "own": sorted(own_ids),
                       "layers": {r["id"]: (["u", "v"] if r["id"] in velocity_only.get(vid, set())
                                            else version_layers(r))
                                  for r in reaches if r["id"] in own_ids}})
    block = {"default": default, "list": listed}
    index["version"], index["versions"] = default, block
    for vid, (vdir, vindex, _) in made.items():
        vindex["version"], vindex["versions"] = vid, block
        _write(vdir / "index.json", vindex)


def river_days(t0: int, end: int, n: int) -> list[tuple[str, int, int, int]]:
    """(name, day start, first step, end step) of each UTC day the window touches."""
    out = []
    for d0 in range(t0, end + 1, DAY):
        i0, i1 = (d0 - t0) // STEP, min(n, (d0 + DAY - t0) // STEP)
        if i0 < i1:
            out.append((utc(d0, "%Y-%m-%d"), d0, i0, i1))
    return out


def publish_river(region_dir: Path, region, store: Store, cdir: Path, reach: str, t0: int, now: int, end: int,
                  ahead: int, datums: dict | None, calibration: dict | None,
                  weather_cache: dict | None = None, done: dict | None = None, hindcast: bool = False,
                  problems: list[dict] | None = None, releases: list | None = None, added: list | None = None,
                  changes_only: bool = False, joined: dict | None = None,
                  river_breaches: list | None = None) -> tuple[dict, list[int]]:
    """One river-routing reach's geometry and day files in `cdir`: its index entry,
    and the issue times of the river forecasts it used. `done` holds each reach
    already published, with its outflow and its water's temperature there, for
    the reaches it joins (a tributary's water mixes in). A what-if's
    `releases` (fdmr_runner.scenario.Release) change this reach's release and
    are carried down it; the change at each gauge goes into `added`. A
    change carried down a reach that joins another river is handed on in
    `joined` (by the river it joins: fdmr_runner.scenario.Joined, #159), and
    the river below takes it from there. `river_breaches`
    (fdmr_runner.scenario.RiverBreach, #159) on this reach each take their
    flow out there, carried down in the same way. With `changes_only`, only
    that: nothing is written."""
    geo = json.loads((region_dir / f"{reach}.json").read_text(encoding="utf-8"))
    line = Centreline(coords=[tuple(c) for c in geo["coords"]], chainage=geo["chainage_m"])
    gauges, chainage = river_chain(region_dir, reach)
    i_now = (now - t0) // STEP
    n = (end - t0) // STEP + 1

    shapes = fit_shapes(gauges, chainage, store, channel_method(region, reach))
    records = []
    assumed: list[dict] = []  # how each gauge was carried past its last reading (#22)
    fc_ends: list[int | None] = []  # last forecast step at each gauge that has a forecast
    readings: list[tuple[str, int]] = []  # each gauge's newest reading used, by its source (#80)
    for g in gauges:
        shape = shapes[g.site]
        vals = store.values(g.source, g.site, g.parameter, t0, now + 1)
        if not vals:
            raise ValueError(f"gauge {g.site} has no discharge in the store")
        measured = regular([(v.t, v.value) for v in vals], t0, STEP, i_now + 1)
        # The gauge's forecast, by its source's adapter (forecast.river_forecast, #180): live, the latest;
        # a hindcast, the issue in force then where its source keeps one (#74).
        fc, who = forecast.river_forecast(store, g.forecast, g.site, t0, STEP, n, now, end, hindcast)
        rule_rec = None
        if fc is None and g.role == "release" and g.release_rule and not hindcast:
            # Not `releases`: that name is this function's what-if changes (#130).
            from . import releases as release_rules

            m_now = next((v for v in reversed(measured) if v is not None), None)
            if m_now is not None:
                fc, rule_rec = release_rules.rule_forecast(store, g.release_rule, m_now, t0, STEP, n, i_now, now)
        flow, fc_end = forecast.extend(measured, fc, i_now, n, BLEND_S // STEP)
        if fc is not None and rule_rec is None:
            fc_ends.append(fc_end)
        last_t = min(vals[-1].t, now)
        readings.append((g.source, last_t))
        if rule_rec is not None:
            how = rule_rec.pop("how") + (f", to {utc(t0 + fc_end * STEP)}, then held" if fc is not None and fc_end is not None else "")
            assumed.append({"input": f"{g.source} {g.site} {g.parameter} ({g.role})", "how": how, "last_reading": last_t, **rule_rec})
            records.append(model.GaugeRecord(chainage[g.site], shape, flow))
            continue
        if fc is None:
            how = "held at its last value" + (" (the reach's top: no forecast or release schedule is published for it)" if g.role == "release" and not g.channel
                                              else " (no forecast is published for this gauge)" if g.channel else "")
        else:
            how = (f"{who}, joined over a day" +
                   (f", to {utc(t0 + fc_end * STEP)}, then held" if fc_end is not None else ", which covers nothing ahead: held"))
        join = forecast.river_join(measured, fc, flow, i_now, STEP, BLEND_S) if fc_end is not None else {}
        assumed.append({"input": f"{g.source} {g.site} {g.parameter} ({g.role})", "how": how, "last_reading": last_t,
                        **({"discharge_join": join} if join else {})})
        records.append(model.GaugeRecord(chainage[g.site], shape, flow))

    # Virtual gauges: estimated storm inflow where an ungauged catchment joins below the last gauge (#116).
    from . import virtual

    inflows = []
    for vg in virtual.for_reach(region_dir, reach):
        q_v, a_v = virtual.series(store, vg, t0, STEP, n, now, hindcast)
        inflows.append((vg["join_km"] * 1000.0, q_v))
        assumed.append(a_v)
    wave_scale, water_factor = corrections(calibration, reach, gauges)
    mine = [c for c in (releases or []) if c.reach == reach]
    incoming = (joined or {}).get(reach, [])
    cut = [b for b in (river_breaches or []) if b.reach == reach]
    if mine or incoming or cut:  # a what-if's changed release, carried down the reach (#130) and on past a join (#159)
        from . import scenario

        length = geo.get("model_length_m", max(chainage.values()))
        base_records = list(records)
        mouth = [0.0] * n
        if mine or incoming:
            records, adds, mouth = scenario.carried_on(records, gauges, mine, t0, STEP, length, wave_scale, water_factor, incoming)
            if added is not None:
                added += adds
        for c in mine:
            rel = next(g for g in gauges if g.role == "release")
            assumed.append({"input": f"what-if: {rel.source} {rel.site} {rel.parameter} (release)",
                            "how": f"set to {c.flow_m3s:g} m3/s from {utc(c.start)} to "
                                   f"{utc(c.end) if c.end else 'the end of the forecast'}; the change carried down the "
                                   "reach at the wave's speed, unchanged in size, to every gauge below"})
        for j in incoming:
            assumed.append({"input": f"what-if: a changed release on {j.source}",
                            "how": f"the change at {j.source}'s mouth added at every gauge below the join "
                                   f"({j.at_m / 1000:.1f} km along {reach}), at the wave's speed from there, unchanged in size"})
        for rb in cut:  # a river's levee breached (#159): a sink, the floodplain a pool, a rough guide
            k = min(range(len(gauges)), key=lambda i: abs(chainage[gauges[i].site] - rb.at_m))
            gauge = next((g for g in gauges if g.site == rb.level_gauge), gauges[k])
            gi = gauges.index(gauge)
            dat = (datums or {}).get(gauge.site)
            gh = store.values(gauge.source, gauge.site, "gage_height", t0, now + STEP)
            if dat is None or not gh:
                raise ValueError(f"{rb.name}: no level at {gauge.site} (its datum and gauge height) for the breach's river level")
            measured_z = [None if v is None else dat + v for v in regular([(v.t, v.value) for v in gh], t0, STEP, i_now + 1)]
            q_new, q_base = scenario.flow_at(records, rb.at_m), scenario.flow_at(base_records, rb.at_m)
            level = scenario.site_level(measured_z, i_now, records[gi].shape, q_base, q_new, rb.level_offset_m)
            sink, pool = scenario.river_sink(rb, level, q_new, t0, STEP)
            j = scenario.Joined(reach, rb.at_m, t0, STEP, sink, rb.name)
            records, adds, m2 = scenario.carried_on(records, gauges, [], t0, STEP, length, wave_scale, water_factor, [j])
            mouth = [x + y for x, y in zip(mouth, m2)]
            if added is not None:
                added += adds
            vol = scenario.pool_volume(max(pool), rb.levels, rb.areas)
            assumed.append({"input": f"what-if: {rb.name}'s levee breached (a rough guide: the routing model is not a flood model)",
                            "how": f"from {utc(rb.at)}, {rb.width_m:g} m wide to {rb.crest_m:g} m at {rb.at_m / 1000:.1f} km, weir "
                                   f"coefficient {rb.coef:g}; the river's level from {gauge.site}'s gauge with "
                                   f"{rb.level_offset_m:+g} m; the floodplain a pool from {rb.levels[0]:g} m: at most "
                                   f"{-min(sink):.0f} m3/s taken, the floodplain to {max(pool):.2f} m ({vol / 1e6:.1f} million m3); "
                                   "what it took carried down the river"})
        if joined is not None and any(mouth):
            changes = routed_changes(region, reach, mouth, lambda cfg: split_share(store, cfg, now))
            # A geometry failure on either branch must leave both untouched.
            transfers = [scenario.Joined(target, centreline_join(region_dir, reach, target),
                                         t0, STEP, delta, reach) for target, delta in changes]
            for transfer in transfers:
                joined.setdefault(transfer.to, []).append(transfer)
    if changes_only:
        return {}, []
    # A downstream main gauge already holds a tributary's water. Past the
    # last gauge there is no such observation: include the routed mouth flow
    # explicitly (including its what-if change, which reached no gauge here).
    routed_length = geo.get("model_length_m", max(chainage.values()))
    routed, routing_assumptions = tributary_inflows(
        region, reach, max(r.chainage for r in records),
        routed_length, n, done or {},
        lambda source, target: centreline_join(region_dir, source, target),
        last_field_mid_m=model.elements_for(routed_length)[-1].mid,
    )
    inflows.extend(routed)
    assumed.extend(routing_assumptions)
    field = model.build(geo.get("model_length_m", max(chainage.values())), records, t0, STEP,
                        wave_scale=wave_scale, water_factor=water_factor, inflows=inflows)
    bed = next((r.get("bed_slope") for r in region.reaches if r["id"] == reach), None)  # NHDPlus, for one-gauge reaches (#79)
    slopes = segment_slopes(gauges, chainage, store, datums or {}, t0, now, bed)
    dispersion = dispersion_field(field, records, slopes)
    # Parcels spread by the cross-channel shear unless the region chose Fischer's K alone (#29).
    from fdmr_plugins import registry

    chosen = next((r.get("maths") for r in region.reaches if r["id"] == reach), None)
    shear = registry.choices("river-routing", chosen)["dispersion"].name == "cross-channel-shear"
    lateral = lateral_field(field, records, slopes) if shear else None
    # A stretch with a dispersion factor of its own (#178: the region's parts.toml, or a stretch
    # carved out as a block): its K times the factor; with the shear, its lateral mixing over it,
    # which makes Taylor's long-time K the factor times as large (K ~ U^2 W^2 / eps).
    from fdmr_plugins import carve

    stretches = carve.stretch_factors(region_dir, reach)
    own = carve.element_factors([(e.start, e.end) for e in field.elements], stretches) if stretches else None
    if own is not None:
        import numpy as np

        dispersion = np.asarray(dispersion, dtype=float) * np.asarray(own)[None, :]
        if lateral is not None:
            lateral = np.asarray(lateral, dtype=float) / np.asarray(own)[None, :]
        assumed.append({"input": "dispersion, part of the reach (#178)",
                        "how": "; ".join(f"{a / 1000:g}-{b / 1000:g} km times {k:g}" for a, b, k in stretches)
                               + (" (its lateral mixing over the factor: the cross-channel shear's K follows)" if shear else "")})
    storage = storage_field(store, next((r.get("groyne_fields") for r in region.reaches if r["id"] == reach), None),
                            field, t0, now, n, i_now, hindcast, assumed)
    # The solid forecast lasts the reach's set days, or as far as every gauge's
    # forecast reaches, whichever is shorter; with no forecast, nothing is solid.
    set_solid, floor = writer.certainty_for(region.reaches, reach)  # region.toml only (#77)
    covered = (min(fc_ends) - i_now) * STEP if fc_ends and None not in fc_ends else 0
    solid = min(set_solid, covered)
    certainty = [round(fdmr_py.certainty_at((i - i_now) * STEP, solid, ahead * DAY, floor), 4) for i in range(n)]

    # Water temperature (specification 7.5), with every tributary already done mixing in.
    temperature, temp_checks, temp_source = None, [], None
    try:
        inflows = []
        for h in region.handoffs:
            # A branch of a divided river is not mixed into: its own release gauge already carries that water.
            if h["to"] == reach and "node" not in h and not h.get("share") and h["from"] in (done or {}):
                q_t, t_t = done[h["from"]]
                if t_t is None:
                    continue
                at = centreline_join(region_dir, h["from"], reach)
                e = min(range(len(field.elements)), key=lambda i: abs(field.elements[i].mid - at))
                inflows.append((e, q_t, t_t))
        res = river_temperature(region_dir, region, store, reach, line, field, records, t0, now, n,
                                weather_cache if weather_cache is not None else {}, inflows, use_forecast=not hindcast)
        if res is not None:
            temperature, temp_checks, temp_source = res
            assumed.append({"input": "release temperature", "how": "held at its last 25 h mean past its last reading"})
            assumed.append({"input": "weather (nearest airport's)", "how": "Weather Service forecast joined over a day, then its last day again; air pressure held at its 25 h mean"})
    except Exception as e:  # noqa: BLE001 - the flow is published whatever happens to the temperature
        print(f"{reach}: temperature FAILED {e}", flush=True)
        if problems is not None:
            problems.append({"step": f"{reach} temperature", "error": str(e)[:300]})
    # Routed to its last gauge, published and drawn only to where it hands its water over (#187).
    k = drawn_elements(line, field.elements, next((r.get("drawn_to") for r in region.reaches if r["id"] == reach), None))
    if done is not None:
        import numpy as np

        done[reach] = (np.array([row[k - 1] for row in field.flow]), None if temperature is None else temperature[:, k - 1])

    (cdir / reach).mkdir(parents=True, exist_ok=True)
    all_widths = element_widths(field, records)
    els, widths = field.elements[:k], all_widths[:k]
    fickian = element_fickian(field, records, slopes)[:k]
    if own is not None and shear:  # the shear's near field lasts as much longer as its lateral mixing is slower (#178)
        fickian = [round(x * f) for x, f in zip(fickian, own)]
    lines = element_lines(line, els)
    register_river_paths(region_dir, reach, lines)
    (cdir / "geometry" / f"{reach}.json").write_text(json.dumps({
        "reach": reach,
        "dims": 1,
        "elements": [{"start_m": round(e.start, 1), "end_m": round(e.end, 1), "width_m": w, "fickian_m": x}
                     for e, w, x in zip(els, widths, fickian)],
        "lines": lines,
        # Each element's form from its line: turn, bending, sinuosity (#27).
        "form": form.forms(line.point_at, [(e.start, e.end) for e in els]),
    }, separators=(",", ":")), encoding="utf-8")

    import numpy as np

    # Each field as one array, read a day at a time below (#35).
    arrays = {id(m): np.asarray(m, dtype=float)[:, :k] for m in (field.flow, field.area, field.velocity, dispersion, lateral, storage)
              if m is not None}
    if temperature is not None:
        temperature = np.asarray(temperature)[:, :k]
        temp_source = None if temp_source is None else np.asarray(temp_source)[:, :k]
    lengths = np.array([e.length for e in els])
    for name, d0, i0, i1 in river_days(t0, end, n):
        flat = lambda m: arrays[id(m)][i0:i1].ravel().tolist()  # noqa: E731  (step by step, every element)
        fdmr_py.write_field_file(
            str(cdir / reach / f"{name}.fdf"), reach, 1, len(els), 1, i1 - i0, d0, STEP,
            [
                ("flow", "m3/s", True, flat(field.flow)),
                ("area", "m2", True, flat(field.area)),
                ("velocity", "m/s", True, flat(field.velocity)),
                ("volume", "m3", True, (arrays[id(field.area)][i0:i1] * lengths).ravel().tolist()),
                ("dispersion", "m2/s", True, flat(dispersion)),
                *([("lateral_mixing", "m2/s", True, flat(lateral))] if lateral is not None else []),
                *([("storage_ratio", "1", True, flat(storage))] if storage is not None else []),
            ],
        )
        if temperature is not None:
            fdmr_py.write_field_file(
                str(cdir / reach / f"{name}.quality.fdf"), f"{reach}:quality", 1, len(els), 1, i1 - i0, d0, STEP,
                [("temperature", "degC", True, temperature[i0:i1].ravel().tolist()),
                 # before the stations' correction: the source it must beat (#103)
                 *([("temperature_source", "degC", True, temp_source[i0:i1].ravel().tolist())] if temp_source is not None else [])],
            )
    # When each forecast used was fetched, by its own source (the store keeps
    # fetch times, not the agencies' issue times).
    issues = [(g.forecast["source"], forecast.forecast_issued(store, g.forecast, g.site, g.parameter, now=now)) for g in gauges if g.forecast]
    entry = {
        "id": reach, "kind": "river-routing", "dims": 1, "elements": len(els), "layers": 1,
        "fields": ["flow", "area", "velocity", "volume", "dispersion", *(["lateral_mixing"] if lateral is not None else []),
                   *(["storage_ratio"] if storage is not None else [])],
        "certainty": certainty,
        **({"quality_fields": ["temperature"], "temperature_checks": temp_checks} if temperature is not None else {}),
        **({"source_fields": {"temperature": "temperature_source"}} if temp_source is not None else {}),
        # Against the whole routed reach, drawn or not: a check of the routing.
        **({"swot_checks": sw} if (sw := swot_checks(region_dir, store, reach, line, field.elements, all_widths, now)) else {}),
        "assumptions": assumed,
    }
    return entry, [(src, x[1]) for src, x in issues if x], readings


TEMPERATURE = "water_temperature"


def centreline_join(region_dir: Path, a: str, b: str) -> float:
    """Where river reach `a` ends on reach `b`, m along b: b's centreline point
    nearest a's last point (from the region's centreline files)."""
    import math

    ga = json.loads((region_dir / f"{a}.json").read_text(encoding="utf-8"))
    gb = json.loads((region_dir / f"{b}.json").read_text(encoding="utf-8"))
    end = ga["coords"][-1]
    k = math.cos(math.radians(end[1]))
    i = min(range(len(gb["coords"])), key=lambda j: math.hypot((gb["coords"][j][0] - end[0]) * k, gb["coords"][j][1] - end[1]))
    return gb["chainage_m"][i]


def on_centreline(line: Centreline, lon: float, lat: float) -> tuple[float, float]:
    """(chainage m, distance m) of the point on the centreline nearest
    (lon, lat): on a segment, between its ends' chainage, not at the nearest
    vertex (#69)."""
    i, f, off, _ = fdmr_geo.nearest_on_line(line.coords, (lon, lat))
    j = min(i + 1, len(line.chainage) - 1)
    return line.chainage[i] + f * (line.chainage[j] - line.chainage[i]), off


def river_temperature(region_dir: Path, region, store: Store, reach: str, line: Centreline, field, records,
                      t0: int, now: int, n: int, weather_cache: dict, inflows: list, use_forecast: bool = True) -> tuple | None:
    """Water temperature for every element and step of a river reach
    (fdmr_plugins.river_routing.heat): the release's measured temperature
    carried down, warming and cooling with the weather of the nearest weather
    zone, tributaries mixing in, then corrected toward every station on the
    reach that measures it. None where the release's temperature is not
    measured. Returns (temperature [step, element], checks, the temperature
    before the stations' correction)."""
    import numpy as np
    from fdmr_plugins.river_routing import heat

    from . import delta as dl

    cfg = next((r for r in region.reaches if r["id"] == reach), {})
    rel = cfg.get("release_temperature")
    rt = region.river_temperature
    zones = rt.get("weather", [])
    if not rel or not zones:
        return None
    times = t0 + STEP * np.arange(n)
    i_now = (now - t0) // STEP

    def measured(source: str, site: str, duration_cut: int) -> np.ndarray:
        vs = [(v.t, v.value) for v in store.values(source, site, TEMPERATURE, t0 - DAY, duration_cut + 1, present=True)]
        g = forecast.on_grid(vs, t0, STEP, n, max_gap_s=6 * 3600)
        return np.array([np.nan if v is None else v for v in g], dtype=float)

    top = measured(rel["source"], rel["site"], now)
    if not np.isfinite(top[: i_now + 1]).any():
        return None
    # Past its last reading the release's water is held at its last 25 h mean (specification 7.5).
    known = np.where(np.isfinite(top))[0]
    last = known[-1]
    hold = float(np.nanmean(top[max(0, last - 99): last + 1]))
    top = np.interp(np.arange(n), known, top[known])
    top[last + 1:] = hold

    els = field.elements
    lonlat = [line.point_at(e.mid) for e in els]
    # The nearest zone by distance on the ground, not raw degrees, which at
    # 38 degrees north stretch east-west (#69).
    zone_of = [min(range(len(zones)), key=lambda z: fdmr_geo.distance_m((lo, la), (zones[z]["lon"], zones[z]["lat"]))) for lo, la in lonlat]
    for z in set(zone_of):
        name = zones[z]["name"]
        if name not in weather_cache:
            w, _ = dl.weather(store, zones[z], t0, n, now, use_forecast=use_forecast)
            w = {k: np.array(v, dtype=float) for k, v in w.items()}
            w["sunlight"] = heat.sunlight(times, zones[z]["lat"], zones[z]["lon"], zones[z].get("elev_m", 0.0), w["cloud_cover"])
            weather_cache[name] = w
    weather = {}
    for k in ("air_temperature", "dew_point", "wind_speed", "cloud_cover", "sunlight"):
        cols = {z: weather_cache[zones[z]["name"]][k] for z in set(zone_of)}
        weather[k] = np.stack([cols[z] for z in zone_of], axis=1)

    # Stations on the reach that measure water temperature (region.toml [[stations]]).
    stations, names = [], []
    for s in region.stations:
        if s.get("reach") != reach or TEMPERATURE not in s["quantities"] or "lon" not in s:
            continue
        x, off = on_centreline(line, s["lon"], s["lat"])
        if off > 500:
            print(f"{reach}: temperature station {s['site']} is {off:.0f} m from the river; left out", flush=True)
            continue
        stations.append((x, measured(s["source"], s["site"], now)))
        names.append(s["site"])
    shapes = [shape_at(records, e.mid)[1] for e in els]
    return heat.reach_temperature(field, shapes, STEP, top, weather, inflows, stations, names, times.astype(float), i_now,
                                  with_source=True)


def swot_checks(region_dir: Path, store: Store, reach: str, line: Centreline, els, widths, now: int) -> dict | None:
    """The river's widths (at each element's median flow) against SWOT's
    measured widths over the last 60 days (region.toml [[river_swot]]): per
    SWOT reach, the median of its passes beside the model's width at the
    element nearest its centre, and over all of them the median ratio."""
    import numpy as np

    cfg = load_region(region_dir).river_swot
    rs = next((c for c in cfg if c["reach"] == reach), None)
    if not rs:
        return None
    mids = np.array([e.mid for e in els])
    rows = []
    for r in rs["reaches"]:
        passes = store.values(swot.SOURCE, r["id"], "width", now - 60 * 86_400, now + 1, present=True)
        vs = [v.value for v in passes]
        if len(vs) < 2:
            continue
        x, off = on_centreline(line, r["lon"], r["lat"])
        if off > 1000:
            continue
        e = int(np.argmin(np.abs(mids - x)))
        qc = [swot.quality(v.qualifier) for v in passes]
        rows.append({"id": r["id"], "km": round(x / 1000, 1), "passes": len(vs),
                     "pass_quality": {q: qc.count(q) for q in ("good", "suspect", "unknown")},
                     "swot_width": round(float(np.median(vs)), 1), "model_width": widths[e]})
    if not rows:
        return None
    ratio = [r["model_width"] / r["swot_width"] for r in rows if r["swot_width"] > 0]
    return {"reaches": len(rows), "median_ratio": round(float(np.median(ratio)), 2) if ratio else None,
            "support": "60-day observed reach median versus representative-flow model element; not pass-time validation",
            "per_reach": rows}


SPLIT_MEAN_S = DAY  # a split's share is the mean of the day's measured flows to the cycle's time (FDMR's choice: a day smooths the 10-minute readings)
SPLIT_LOOK_S = 7 * DAY  # a gauge silent this long gives no share, and the split is left out of the cycle (FDMR's choice)


def split_share(store: Store, cfg: dict, now: int) -> float:
    """Where a river divides (region.toml handoffs `share`): the share of its
    water entering one branch, measured at the branches' own gauges, the
    mean of each over the day to `now`: Q(site) / sum of Q(of). Before the
    day, a gauge's latest week serves."""
    means = {}
    for site in cfg["of"]:
        vals = store.values(cfg["source"], site, cfg.get("parameter", "discharge"), now - SPLIT_LOOK_S, now + 1)
        if not vals:
            raise ValueError(f"{site} has given no discharge in {SPLIT_LOOK_S // DAY} days")
        last = vals[-1].t
        day = [v.value for v in vals if v.t > last - SPLIT_MEAN_S]
        means[site] = sum(day) / len(day)
    total = sum(means.values())
    if total <= 0:
        raise ValueError(f"the branches {cfg['of']} carry no water")
    # Keep the unrounded fractions for routing. Independent rounding at a
    # half-step can make two complementary shares fail the sum check.
    return means[cfg["site"]] / total


def join_at(cdir: Path, a: str, b: str) -> float:
    """Where line reach `a` ends on line reach `b`: the chainage (m) of b's
    nearest point to a's last point, from their published geometries."""
    import math

    ga = json.loads((cdir / "geometry" / f"{a}.json").read_text(encoding="utf-8"))
    gb = json.loads((cdir / "geometry" / f"{b}.json").read_text(encoding="utf-8"))
    end = ga["lines"][-1][-1]
    k = math.cos(math.radians(end[1]))
    best, at = math.inf, 0.0
    for el, line in zip(gb["elements"], gb["lines"]):
        seg = [0.0]
        for p, q in zip(line, line[1:]):
            seg.append(seg[-1] + math.hypot((q[0] - p[0]) * k, q[1] - p[1]))
        total = seg[-1] or 1.0
        for p, s in zip(line, seg):
            d = math.hypot((p[0] - end[0]) * k, p[1] - end[1])
            if d < best:
                best, at = d, el["start_m"] + (el["end_m"] - el["start_m"]) * s / total
    return round(at, 1)


def model_version(region_dir: Path, calibration: dict | None) -> dict:
    """What this cycle ran with, as short fingerprints (#9): the code (every
    module of the Python packages and the compiled engine), the region's
    package (its configs and centrelines), and the calibration. Two cycles
    with the same fingerprints ran the same maths on the same settings."""
    import hashlib

    def digest(files: list[Path], base: Path) -> str:
        h = hashlib.sha256()
        for f in sorted(files):
            h.update(str(f.relative_to(base)).encode())
            h.update(f.read_bytes())
        return h.hexdigest()[:12]

    pkg = Path(__file__).resolve().parents[1]
    code = [f for f in pkg.rglob("*.py") if "tests" not in f.parts]
    if getattr(fdmr_py, "__file__", None):
        code.append(Path(fdmr_py.__file__).resolve())
    code_base = Path(os.path.commonpath([str(f) for f in code]))
    region_files = [f for f in Path(region_dir).rglob("*") if f.is_file()]
    return {"code": digest(code, code_base), "region": digest(region_files, Path(region_dir)),
            "calibration": hashlib.sha256(json.dumps(calibration or {}, sort_keys=True).encode()).hexdigest()[:12]}


def release() -> str | None:
    """The release this code is (#171), such as "1.1.0": the installed fdmr
    package's version, which is python/pyproject.toml's. Run from a source
    tree that was never installed, that file's own; None if neither says."""
    from importlib import metadata

    try:
        return metadata.version("fdmr")
    except metadata.PackageNotFoundError:
        source = Path(__file__).resolve().parents[1] / "pyproject.toml"
        if source.exists():
            return tomllib.loads(source.read_text(encoding="utf-8"))["project"]["version"]
        return None


def cycle_times(region_dir: Path, region, store: Store, days: int, ahead: int, as_of: int | None = None) -> tuple:
    """A cycle's main reach (the region's first river-routing reach, or None
    for a pure network region), its "now" (the latest time every main gauge of
    that reach has reported, or `as_of`), the start of its window, its end, and
    its steps."""
    reach = next((r["id"] for r in region.reaches if r.get("kind") == "river-routing"), None)
    if reach is not None:
        gauges, _ = river_chain(region_dir, reach)
        latest = [store.latest(g.source, g.site, g.parameter) for g in gauges]
        if any(x is None for x in latest):
            raise ValueError("a main gauge has no discharge in the store")
        now = (as_of if as_of is not None else min(t for t, _ in latest)) // STEP * STEP
    else:
        net = next((r for r in region.reaches if r.get("network")), None)
        if net is not None:
            from fdmr_plugins import open_network

            cfg, _ = open_network.load(region_dir, net["network"])
            sea = next(j["stage"] for j in cfg["junctions"] if "stage" in j)
            last = store.latest(sea["source"], sea["site"], "water_level")
            if last is None:
                raise ValueError(f"no level at {sea['site']} in the store")
            now = (as_of if as_of is not None else last[0]) // STEP * STEP
        else:
            latest = [
                x for s in region.stations for q in s.get("quantities", [])
                if q in ("water_level", "discharge")
                and (x := store.latest(s.get("source", region.gauge_source), s["site"], q)) is not None
            ]
            if not latest:
                raise ValueError("no station readings in the store")
            now = (as_of if as_of is not None else max(t for t, _ in latest)) // STEP * STEP
    t0 = (now - days * DAY) // DAY * DAY
    end = now + ahead * DAY
    return reach, now, t0, end, (end - t0) // STEP + 1


def river_changes(region_dir: Path, store: Store, releases: list, calibration: dict | None = None,
                  days: int = 14, ahead: int = 14, river_breaches: list | None = None) -> list:
    """A what-if's changed releases (fdmr_runner.scenario.Release) carried
    down their reaches as the cycle will carry them: the change at each gauge
    (scenario.Added), for the Delta's run to take where a gauge is one of its
    inputs. Nothing is written."""
    region = load_region(region_dir)
    _, now, t0, end, _ = cycle_times(region_dir, region, store, days, ahead)
    added: list = []
    joined: dict = {}
    cut = river_breaches or []
    datums = held_datums(region, store) if cut else None
    for rid in downstream_order(region, {c.reach for c in releases} | {b.reach for b in cut}):  # below a join after it (#159)
        publish_river(region_dir, region, store, Path("."), rid, t0, now, end, ahead, datums, calibration,
                      releases=releases, added=added, changes_only=True, joined=joined, river_breaches=cut)
    return added


def channel_places(geometry: dict, ids: list[int]) -> tuple[list[int], list[int]]:
    """A network's channels by their place in its geometry's `elements`, from
    their ids (DWR's channel numbers); and the ids it does not have."""
    at = {e["id"]: i for i, e in enumerate(geometry["elements"])}
    return [at[c] for c in ids if c in at], [c for c in ids if c not in at]


def _finish_cycle(build: Path, final: Path, *, native_fields: bool) -> None:
    """Prepare the complete issue before the caller moves its public pointer.

    A native pass has no experimental replacements. Its field values therefore
    match the forecasts already recorded in the ledger. Never give a failed
    conversion a publication receipt, even if the previous issue is available.
    """
    if not native_fields:
        os.rename(build, final)
        return

    from .native import stage

    stage(build, final, link_unchanged=True)
    # Only the disposable build tree is retired. Fresh index files and links
    # to the original field data are already installed in the new directory.
    shutil.rmtree(build, ignore_errors=True)


def publish(
    region_dir: Path,
    store: Store,
    out_dir: Path,
    days: int,
    datums: dict[str, float | None] | None = None,
    ahead: int = 14,
    calibration: dict | None = None,
    extra_reaches: list[Path] | None = None,
    as_of: int | None = None,
    trial: dict | None = None,
    whatif: dict | None = None,
    versions: dict[str, list[Path]] | None = None,
    native_fields: bool = False,
    version_currents: bool = False,
) -> Path:
    """Publish a cycle. With `as_of` (a hindcast), the cycle's "now" is that
    time: nothing measured after it is read; river forecasts are the issue in
    force then where it was kept (fdmr_adapters.cnrfc, archived from 26 Nov
    2026), and release rules and weather forecasts hold; its overlays and
    ledger are left to the caller. With `trial` ({"name", "maths": {reach or
    "*": {part: name}}}, issue #26), the reaches run those registered maths in
    place of the region's, and the cycle says so (index.json `trial`). With
    `whatif` (fdmr_runner.whatif, #130: {"id", "title", "releases", "maths",
    "about"}), its changed releases are carried down the rivers, its maths
    replace the region's as a trial's do, the cycle says so (index.json
    `whatif`), and nothing is kept in the prediction ledger. With `versions`
    (version id: the folders of the reaches it publishes itself, #172), the
    region's other model versions are published beside the default
    (publish_versions). With native_fields the assembled cycle passes through
    the prescribed cell rules before publication. All numerical data stay fixed."""
    region = load_region(region_dir)
    from . import display_water

    # Refuse a broken configured mask before doing work or promoting a cycle.
    # Omitting its index key would silently restore unmasked ambient symbols.
    display_water.read(Path(region_dir))
    if whatif and whatif.get("maths"):
        trial_maths = whatif["maths"]
    else:
        trial_maths = trial["maths"] if trial else None
    if trial_maths:
        from fdmr_plugins import registry

        for r in region.reaches:
            # "*" reaches every reach whose kind has that part; a named reach must have it.
            parts = {**registry.REGISTER.get(r.get("kind"), {}), **registry.REGISTER["all"]}
            every = {p: m for p, m in trial_maths.get("*", {}).items() if p in parts}
            over = {**every, **trial_maths.get(r["id"], {})}
            if over and r.get("kind") in registry.REGISTER:
                r["maths"] = {**(r.get("maths") or {}), **over}
                registry.choices(r["kind"], r["maths"])  # an unknown or unregistered choice stops the trial
    reach, now, t0, end, n = cycle_times(region_dir, region, store, days, ahead, as_of)
    hindcast = as_of is not None
    river_ids = downstream_order(region)

    # Built in a folder of its own and renamed into place when whole: a cycle
    # whose "now" has not moved (a gauge that has not reported since) gets a
    # new folder beside the live one, never written over it (#53).
    cycle = utc(now, "%Y%m%dT%H%MZ")
    cdir = out_dir / f".building-{cycle}-{os.getpid()}"
    if cdir.exists():
        shutil.rmtree(cdir)
    (cdir / "geometry").mkdir(parents=True)

    # Compute tributaries before receiving rivers. Restore the primary river
    # to the first index position only after all inflows have been routed.
    entries, fetched, newest = [], [], []
    weather_cache: dict = {}
    done: dict = {}
    joined: dict = {}  # a what-if's changes handed on at a join, by the river below (#159)
    # Everything that failed or was left out this cycle (#55): published in
    # index.json, and the cycle's status is "degraded" if there is any.
    problems: list[dict] = []
    for rid in river_ids:  # upstream reaches first
        try:
            entry, issued, read = publish_river(region_dir, region, store, cdir, rid, t0, now, end, ahead, datums, calibration,
                                          weather_cache, done, hindcast=hindcast, problems=problems,
                                          releases=(whatif or {}).get("releases"), joined=joined,
                                          river_breaches=(whatif or {}).get("river_breaches"))
        except Exception as e:  # noqa: BLE001
            if rid == reach:
                raise
            print(f"{rid}: FAILED {e}", flush=True)
            problems.append({"step": f"{rid} (left out of this cycle)", "error": str(e)[:300]})
            continue
        entries.append(entry)
        fetched += issued
        newest += read
    entries.sort(key=lambda e: e["id"] != reach)  # the main river first
    day_names = [d[0] for d in river_days(t0, end, n)]

    # How old each source's newest measured reading used is, by the gauges' own
    # sources, and how long ago each forecast source was fetched (#80).
    data_age: dict[str, int] = {}
    for src, t in newest:
        data_age[src] = min(data_age.get(src, 1 << 62), int(time.time() - t))
    fetch_age: dict[str, int] = {}
    for src, t in fetched:
        fetch_age[src] = max(fetch_age.get(src, 0), int(time.time() - t))
    import uuid

    index = {
        "publication_token": uuid.uuid4().hex,
        "format": "fdmr-flow-field",
        "format_version": [1, 0],  # worked out from what was written, below
        "region": region.id,
        "timezone": region.timezone,  # the region's own clock, for the page's dates (#67)
        **({"initial_view": region.initial_view} if region.initial_view else {}),
        "model_version": model_version(region_dir, calibration),
        **({"release": v} if (v := release()) else {}),  # the release that made it, beside its fingerprints (#171)
        "cycle": utc(now),
        "created": utc(time.time()),
        "time": {"start": utc(t0), "step_s": STEP, "days": day_names},
        "now": utc(now),
        "data_age_s": data_age,
        **({"forecast_fetch_age_s": fetch_age} if fetch_age else {}),
        **({"trial": {"name": trial["name"], "maths": trial["maths"]}} if trial else {}),
        **({"whatif": whatif["about"]} if whatif else {}),
        "reaches": entries,
        "status": "ok",
    }
    if region.versions:  # the model version this cycle is, where the region publishes several (#172)
        index["version"] = region.versions["default"]
    # A configured ocean reach can be skipped before its first publication.
    from .drivers import DRIVER

    sea_driver = DRIVER["cmems-sea"]
    expected_sea = set()
    if not (hindcast or whatif or trial) and (Path(region_dir) / sea_driver.config).is_file():
        expected_sea = {r["id"] for r in region.reaches
                        if r.get("kind") == sea_driver.kind and sea_driver.matches(r)}
    reach_age: dict[str, int] = {}
    for extra in extra_reaches or []:
        if not (extra / "reach.json").exists():
            # Empty latest directory after an interrupted first publication.
            label = next((rid for rid in expected_sea
                          if extra.parts[-4:] == (rid, region.id, "published", "latest")), extra)
            problems.append({"step": f"linked reach {label}", "error": "not published: no reach.json there"})
            continue
        add_reach(cdir, extra, index)
        linked = index["reaches"][-1]
        reach_age[linked["id"]] = age = int(time.time()) - stamp(linked["now"])
        if age > STALE_REACH_S and not hindcast:
            problems.append({"step": f"linked reach {linked['id']}", "error": f"last run {age // 3600} h ago"})
        problems += [{"step": f"{linked['id']} {p['step']}", "error": p["error"]} for p in linked.get("problems", [])]
    if reach_age:
        index["reach_age_s"] = reach_age  # how old each reach published on its own schedule is
    # The maths each reach ran, from the register (fdmr_plugins.registry, #10):
    # a region's unknown choice stops the cycle rather than being swapped.
    from fdmr_plugins import registry

    chosen = {r["id"]: r.get("maths") for r in region.reaches}
    runs = {r["id"]: r.get("parts") for r in region.reaches}  # a reach running only some of its kind's parts names them
    for r in index["reaches"]:
        rec = registry.record(r["kind"], chosen.get(r["id"]))
        r["maths"] = {p: m for p, m in rec.items() if p in runs[r["id"]]} if runs.get(r["id"]) else rec
    ids = {r["id"] for r in index["reaches"]}
    at_node = [h for h in region.handoffs if h["from"] in ids and h["to"] in ids and "node" in h]
    joins = [{k: h[k] for k in ("from", "to", "node") if k in h} for h in at_node]
    # The network's channels whose water the reach handing over already draws
    # (region.toml `drawn_by_from`, #189): by their place in its geometry.
    for j, h in zip(joins, at_node):
        if not h.get("drawn_by_from"):
            continue
        try:
            geo = json.loads((cdir / "geometry" / f"{h['to']}.json").read_text(encoding="utf-8"))
            j["hidden"], missing = channel_places(geo, h["drawn_by_from"])
        except (OSError, ValueError, KeyError) as e:
            missing = [f"geometry unread: {e}"]
        if missing:
            problems.append({"step": f"handoff {h['from']} to {h['to']}", "error": f"drawn_by_from: {h['to']} has no channels {missing}"[:300]})
    # A river reach ending on another (a tributary joining a river): where along it.
    lines = {r["id"] for r in index["reaches"] if r.get("dims") == 1 and not r.get("network")}
    for h in region.handoffs:
        if h["from"] in lines and h["to"] in lines and "node" not in h:
            j = {"from": h["from"], "to": h["to"], "at_m": join_at(cdir, h["from"], h["to"])}
            if h.get("share"):  # a river dividing in two: the measured share entering this branch
                try:
                    j["share"] = round(split_share(store, h["share"], now), 4)
                except ValueError as e:
                    problems.append({"step": f"split {h['from']} to {h['to']}", "error": str(e)[:300]})
                    continue
            joins.append(j)
    # A network reach meeting a mesh reach (the Delta and the Bay): the join is
    # worked out from their two geometries (fdmr_runner.handoff).
    kinds = {r["id"]: r for r in index["reaches"]}
    for h in region.handoffs:
        a, b = kinds.get(h["from"]), kinds.get(h["to"])
        if a and b and a.get("network") and b.get("dims") == 2:
            from .handoff import network_problem, network_to_mesh

            geo = lambda r: json.loads((cdir / "geometry" / f"{r}.json").read_text(encoding="utf-8"))  # noqa: E731
            net, sea = geo(h["from"]), geo(h["to"])
            join = network_to_mesh(h["from"], net, h["to"], sea, h.get("expected_channels"))
            _return_crossings(cdir, h, net, sea, join)
            joins.append(join)
            if problem := network_problem(join):
                problems.append(problem)
        elif a and b and a.get("dims") == 2 and b.get("dims") == 2:
            # Two meshes meeting along a line (a bay and its coast, #113): each
            # mesh's edges keyed by the other's id pass parcels to it.
            from .handoff import mesh_to_mesh

            geo = lambda r: json.loads((cdir / "geometry" / f"{r}.json").read_text(encoding="utf-8"))  # noqa: E731
            j = mesh_to_mesh(h["from"], geo(h["from"]), h["to"], geo(h["to"]))
            if j is None:
                raise ValueError(f"declared mesh handoff {h['from']} to {h['to']} has no reciprocal seam edges")
            joins.append(j)
        elif a and b and a.get("network") and b.get("kind") == "canal-network":
            # A network's exports carrying on into the canals (fdmr_runner.canals):
            # each named export enters its canal's first junction.
            g = json.loads((cdir / "geometry" / f"{h['to']}.json").read_text(encoding="utf-8"))
            joins.append({"from": h["from"], "to": h["to"], "outlets": [{"export": i["export"], "node": i["node"]} for i in g["inlets"]]})
    if joins:
        index["handoffs"] = joins  # format 1.1: where parcels leaving one reach enter the next
    # The version from what was written: 1.2's layered fields; 1.1's handoffs,
    # or a reach on its own time axis or of another dimension; else 1.0 (#80).
    if index.get("handoffs") or any(r.get("time") or r.get("dims", 1) != 1 for r in index["reaches"]):
        index["format_version"] = [1, 1]
    if any(r.get("layered") for r in index["reaches"]):
        index["format_version"] = [1, 2]  # 1.2: a reach's fields in layers too (#122)
    if any(r.get("views") for r in index["reaches"]):
        index["format_version"] = [1, 3]  # 1.3: a mesh reach's currents in views over the depth (#111)
    if hindcast:
        index["hindcast"] = {"as_of": utc(now), "inputs": forecast.HINDCAST_NOTE}
    # What follows from the water: X2 and the stations' readings, the
    # sturgeon and bloom forecasts, the flood stages (derived).
    if not hindcast:
        derived(region_dir, cdir, index, store, problems)
    # The region's charted features (tools/enc.py, #108): built off-cycle into
    # its region data, copied as they are, so the viewer reads them with the rest.
    charts = Path(region_dir) / "charts.json"
    if not hindcast and charts.exists():
        shutil.copyfile(charts, cdir / "charts.json")
        index["charts"] = "charts.json"
    # Whether the region has a seabed (tools/seabed.py, #107): built off-cycle
    # beside the basemap, where the region has seabed.toml. The viewer asks
    # for basemap/<region>.seabed.json only where this says so (#165).
    if (Path(region_dir) / "seabed.toml").exists():
        index["seabed"] = True
    # Places to start a spill at sea (#114): the region's own list, for the map's menu.
    sp = Path(region_dir) / "spills.toml"
    if not hindcast and sp.exists():
        spc = tomllib.loads(sp.read_text(encoding="utf-8"))
        (cdir / "spills.json").write_text(json.dumps({"sites": spc.get("site", []), "beaches": spc.get("beach", []),
                                                      "near_m": spc.get("near_m", 1000.0)}, separators=(",", ":")), encoding="utf-8")
        index["spills"] = "spills.json"
    # Cartographic support for ambient symbols only; hydraulic state is untouched.
    display_water.publish(Path(region_dir), cdir, index)
    # Water no reach carries, as grey dots (fdmr_runner.water_audit, issue #117).
    uw = Path(region_dir) / "uncovered_water.json"
    if not hindcast and uw.exists():
        try:
            from . import water_audit

            a = json.loads(uw.read_text(encoding="utf-8"))
            (cdir / "unmodelled_water.json").write_text(json.dumps(
                {"points": water_audit.dots(a), "built": a.get("built"), "attribution": a.get("attribution")},
                separators=(",", ":")), encoding="utf-8")
            index["unmodelled_water"] = "unmodelled_water.json"
        except Exception as e:  # the water is published whatever happens to the dots
            print(f"unmodelled water FAILED {e}", flush=True)
            problems.append({"step": "unmodelled water", "error": str(e)[:300]})
    # The last fetch's own account of what it could not get (fdmr_runner.fetch).
    # Both are kept beside the store; a store in memory has neither, nor a ledger.
    beside = store.folder
    fs = beside / f"fetch-status-{index['region']}.json" if beside else None
    if fs and fs.exists():
        index["fetch_status"] = json.loads(fs.read_text(encoding="utf-8"))
    # The cycle's own steps before this one, as cycle.sh recorded them (runner/schedule).
    cs = beside / f"cycle-steps-{index['region']}.json" if beside and not whatif else None
    if cs and cs.exists() and not hindcast:
        try:
            steps = json.loads(cs.read_text(encoding="utf-8"))
            index["cycle_steps"] = steps
            problems += [{"step": s["step"], "error": "failed"} for s in steps if not s.get("ok")]
        except ValueError as e:
            problems.append({"step": "cycle steps", "error": f"unreadable: {e}"})
        # Do not invent a failed step or duplicate an existing failure.
        for rid in sorted(expected_sea - ids):
            if not any(p["step"] in (rid, f"linked reach {rid}") for p in problems):
                problems.append({"step": f"linked reach {rid}", "error": "no offshore forecast available"})
    # The prediction ledger (fdmr_runner.ledger): this cycle's predictions kept
    # when due, and every kept prediction scored against what was measured.
    if beside and not hindcast and not whatif:  # a what-if's water is not a forecast to keep
        try:
            from . import ledger

            skill = ledger.run(region_dir, cdir, index, store, beside / "ledger" / f"{index['region']}.sqlite", int(time.time()))
            (cdir / "skill.json").write_text(json.dumps(skill, separators=(",", ":"), allow_nan=False), encoding="utf-8")
            index["skill"] = "skill.json"
            print(f"ledger: kept {skill['kept_this_cycle']} values; {skill['cycles']} cycles scored", flush=True)
        except Exception as e:  # a record; the water is published whatever happens to it
            print(f"ledger FAILED {e}", flush=True)
            problems.append({"step": "prediction ledger", "error": str(e)[:300]})
    # The kind of place each network reach's channels and pools are, and the
    # burial of what settles in its pools (regions/<id>/places.toml, #32): for
    # a released substance's uptake by place.
    if (places := places_json(Path(region_dir))) is not None:
        (cdir / "places.json").write_text(json.dumps(places, separators=(",", ":")), encoding="utf-8")
        index["places"] = "places.json"
    # The region's other model versions beside this one, the default (#172):
    # a live cycle's only; a hindcast, a trial and a what-if are the default's.
    if version_currents and (not region.versions or not versions or hindcast or trial or whatif):
        raise ValueError("version currents require a live cycle with a declared network alternative")
    if region.versions:
        if not (hindcast or trial or whatif):
            publish_versions(region, Path(region_dir), cdir, index, versions or {}, store, problems,
                             beside / "ledger" / f"{index['region']}.sqlite" if beside else None,
                             version_currents=version_currents)
    elif versions:
        problems.append({"step": "versions", "error": f"given {sorted(versions)}, but the region declares none ([versions])"})
    if problems:
        index["problems"] = problems
        index["status"] = "degraded"

    final, k = out_dir / cycle, 1
    while final.exists():  # the same "now" published again: the next revision
        k += 1
        final = out_dir / f"{cycle}.r{k}"
    index["cycle"] = final.name
    (cdir / "index.json").write_text(json.dumps(index, separators=(",", ":")), encoding="utf-8")
    _finish_cycle(cdir, final, native_fields=native_fields)
    writer.swap_link(out_dir, final.name, "current")
    if beside and not hindcast and not whatif and not trial:
        try:
            from . import ledger
            import math

            ledger.mark_published(beside / "ledger" / f"{index['region']}.sqlite", index, math.ceil(time.time()))
        except Exception as e:
            # A missing receipt makes the contest decline a prospective claim.
            print(f"publication receipt FAILED {e}", flush=True)
    # The region's own written record of its assumptions, beside its cycles,
    # for assumptions.html (#89); replaced whole, never in place.
    written = Path(region_dir) / "assumptions.html"
    if written.exists():
        tmp = out_dir / ".assumptions.html.tmp"
        shutil.copyfile(written, tmp)
        os.replace(tmp, out_dir / "assumptions.html")
    return final


def places_json(region_dir: Path) -> dict | None:
    """The region's places.toml as the viewer reads it (docs/format.md,
    places.json), or None where the region gives none: `reaches`, per network
    reach, the kind of place its channels are, each pool's kind, and the
    burial of what settles in its pools, m/s of accretion over the mixed
    layer's depth, m; and `substances`, the region's own values for the
    substance library (each number without its source, which the file keeps)."""
    import tomllib

    f = region_dir / "places.toml"
    if not f.exists():
        return None
    raw = tomllib.loads(f.read_text(encoding="utf-8"))

    def values(t):
        if isinstance(t, dict):
            return t["value"] if "value" in t and "source" in t and "what" not in t else {k: values(v) for k, v in t.items()
                                                                                          if k != "source"}
        if isinstance(t, list):
            return [values(v) for v in t]
        return t

    out = {"reaches": {}, "substances": values(raw.get("substances", {}))}
    for reach, r in raw.items():
        if not isinstance(r, dict) or "pools" not in r:
            continue
        b = r.get("burial")
        out["reaches"][reach] = {
            "channels": r.get("channels"),
            "pools": {k: v["kind"] for k, v in r["pools"].items()},
            **({"burial": {"accretion_m_s": b["accretion_cm_yr"] / 100 / (365.25 * 86400), "mixed_m": b["mixed_cm"] / 100}} if b else {}),
        }
    return out


CYCLE = re.compile(r"\d{8}T\d{4}Z(\.r\d+)?$")  # a cycle's folder; .r2, .r3: the same "now" published again


def _order(name: str) -> tuple[str, int]:
    base, _, r = name.partition(".r")
    return base, int(r) if r else 1


def prune(out_dir: Path, keep: int) -> list[str]:
    """Remove all but the newest `keep` cycles, never the current one, and any
    folder an interrupted publish left half built over an hour ago. Returns what was removed."""
    current = os.readlink(out_dir / "current") if (out_dir / "current").is_symlink() else None
    cycles = sorted((p.name for p in out_dir.iterdir() if p.is_dir() and not p.is_symlink() and CYCLE.match(p.name)), key=_order)
    gone = [c for c in cycles[: max(0, len(cycles) - keep)] if c != current]
    gone += [p.name for p in out_dir.glob(".building-*") if p.is_dir() and time.time() - p.stat().st_mtime > 3600]
    for c in gone:
        shutil.rmtree(out_dir / c)
    return gone


def held_datums(region, store: Store) -> dict[str, float | None]:
    """Each release and main gauge's datum (m) as fetch kept it in the store
    (fdmr_runner.fetch, #52); None where none is held: no measured slope there."""
    usgs = UsgsAdapter(store)
    return {g.site: usgs.held_datum(g.site)[1] for g in region.gauges if g.role in ("release", "main") and g.source == SOURCE}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("store")
    ap.add_argument("out")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--ahead", type=int, default=14)
    ap.add_argument("--keep", type=int, default=3, help="cycles to keep, the newest first")
    ap.add_argument("--calibration", help="the calibration file written by fdmr_runner.calibrate")
    ap.add_argument("--native-fields", action="store_true",
                    help="validate and publish each version through the native prescribed cell interface")
    ap.add_argument("--with-reach", action="append", default=[], help="a reach published on its own schedule, to include (repeatable)")
    ap.add_argument("--as-of", help="a hindcast: publish as of this past time (UTC, 2026-11-21T00:00)")
    ap.add_argument("--version-currents", action="store_true",
                    help="project an alternative network's forecast flow change through shared hourly meshes")
    ap.add_argument("--version", action="append", default=[], metavar="ID=DIR",
                    help="a reach another model version publishes itself, as a linked reach's folder (repeatable; #172)")
    args = ap.parse_args(argv)
    versions: dict[str, list[Path]] = {}
    for v in args.version:
        vid, sep, folder = v.partition("=")
        if not sep or not vid or not folder:
            ap.error(f"--version {v!r}: give ID=DIR")
        versions.setdefault(vid, []).append(Path(folder))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    region = load_region(args.region)
    store = Store(args.store)
    datums = held_datums(region, store)
    cal_path = Path(args.calibration) if args.calibration else None
    calibration = json.loads(cal_path.read_text(encoding="utf-8")) if cal_path and cal_path.exists() else None
    extra = [Path(p) for p in args.with_reach]  # one not there is a problem the cycle reports (#55)
    cdir = publish(Path(args.region), store, out, args.days, datums=datums, ahead=args.ahead,
                   calibration=calibration, extra_reaches=extra, versions=versions, native_fields=args.native_fields,
                   version_currents=args.version_currents,
                   as_of=int(datetime.fromisoformat(args.as_of).replace(tzinfo=timezone.utc).timestamp()) if args.as_of else None)
    # Each file once: a version's folder hard-links the default's.
    size = sum({(s.st_dev, s.st_ino): s.st_size for s in (f.stat() for f in cdir.rglob("*") if f.is_file())}.values())
    print(f"published {cdir} ({size / 1e6:.1f} MB)")
    gone = prune(out, max(1, args.keep))
    if gone:
        print(f"removed {len(gone)} older cycles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
