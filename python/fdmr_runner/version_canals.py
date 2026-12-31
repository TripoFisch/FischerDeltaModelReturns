"""Derive a version's dependent canals from its own upstream water before scoring."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np

from fdmr_plugins import canal

from . import canals
from .native.reach import Reach


def dependency(region, index: dict, changed: set[str]) -> str | None:
    """A copied canal is valid only while its upstream provider is unchanged."""
    reaches = {e["id"]: e for e in index["reaches"]}
    attached = [h for h in region.handoffs if h["from"] in changed
                and reaches.get(h["to"], {}).get("kind") == canal.KIND]
    joins = [h for h in index.get("handoffs", []) if h["from"] in changed and "outlets" in h]
    if not attached and not joins:
        return None
    if len(attached) != 1 or len(joins) != 1 or canal.REACH in changed:
        raise ValueError("a changed network needs exactly one unambiguous derived canal handoff")
    h = attached[0]
    if (h["from"] != joins[0]["from"] or h["to"] != joins[0]["to"] or h["to"] != canal.REACH
            or not reaches[h["from"]].get("network")):
        raise ValueError("changed network and canal declaration disagree")
    return h["from"]


def _intakes(net: dict, canal_geo: dict, outlets: list[dict]) -> list[tuple[int, list[int]]]:
    exports = [e["name"] for e in net["exports"]]
    desired = [(i["export"], i["node"]) for i in canal_geo["inlets"]]
    if (not desired or len({name for name, _ in desired}) != len(desired)
            or sorted((o["export"], o["node"]) for o in outlets) != sorted(desired)):
        raise ValueError("canal outlet names or receiving nodes differ")
    result = []
    for name, _ in desired:
        if exports.count(name) != 1:
            raise ValueError(f"missing or ambiguous canal intake {name}")
        export = next(e for e in net["exports"] if e["name"] == name)
        if ("node" in export) == ("pool" in export):
            raise ValueError(f"ambiguous export location for {name}")
        kind = "node" if "node" in export else "pool"
        shares = sum(e.get(kind) == export[kind] for e in net["exports"])
        at, neighbours = canals._intake(net, name)
        if not neighbours or shares != 1:
            raise ValueError(f"unresolved or shared aggregate export for {name}")
        result.append((at, neighbours))
    return result


def _read(day, digest, fields):
    """Select only intake slots from the native array, before expansion to floats."""
    data = day.path.read_bytes()
    layout = day.layout
    if len(data) != layout.size:
        raise ValueError("incomplete donor day")
    digest.update(hashlib.sha256(data).digest())
    result = {}
    for name, positions in fields.items():
        col = layout.column(name)
        result[name] = col.decode(layout.raw(data, col)[:, 0, positions]).astype(float)
    return result


def _records(network: Reach, intakes, audit):
    net = network.entry
    fields = [f for f in net.get("quality_fields", []) if f not in net.get("bed_fields", [])]
    # Use the same connected-channel mean and volume lag as the reference.
    # Keep this source change separate from any change in intake physics.
    donors = sorted({x for _, channels in intakes for x in channels})
    at = {value: i for i, value in enumerate(donors)}
    groups = [[at[n] for n in ids] for _, ids in intakes]
    units, days, clocks, flows = {}, [], [], []
    quality = {f: [] for f in fields}
    expected = {"ec": "uS/cm", "salinity": "psu", "temperature": "degC", "ssc": "mg/L"}
    digest = hashlib.sha256()
    for d in net["time"]["days"]:
        day = network.days["nodes", d]
        layout = day.layout
        if (layout.column("export").unit != "m3/s" or canals.STEP_S % layout.stride
                or layout.stride != net["time"]["step_s"]):
            raise ValueError("canal export units or clock")
        q = _read(day, digest, {"export": [p for p, _ in intakes]})["export"]
        if not np.isfinite(q).all() or (q < 0.).any():
            raise ValueError("invalid canal pumping record")
        days.append((d, layout.start, layout.stride, layout.steps))
        clocks.append(np.asarray(layout.times))
        flows.append(q)
        if not fields:
            continue
        quality_day = network.days["quality", d]
        values = _read(quality_day, digest, dict.fromkeys(fields, donors))
        for f in fields:
            unit = quality_day.layout.column(f).unit
            if not unit or unit != expected.get(f, unit) or units.setdefault(f, unit) != unit:
                raise ValueError(f"canal source unit changed for {f}")
            v = values[f]
            if not np.isfinite(v).all():
                raise ValueError(f"incomplete donor water for {f}")
            quality[f].append(np.column_stack([v[:, ids].mean(axis=1) for ids in groups]))
    t = np.concatenate(clocks)
    issue = datetime.fromisoformat(net["now"].replace("Z", "+00:00"))
    if (issue.tzinfo is None or not t[0] <= issue.timestamp() <= t[-1]
            or len(net["certainty"]) != len(t) or t[0] % net["time"]["step_s"]):
        raise ValueError("unaligned canal source issue or certainty")
    audit.update(intake_files_sha256=digest.hexdigest(), start_s=int(t[0]), end_s=int(t[-1]),
                 step_s=net["time"]["step_s"], source_steps=len(t))
    return t, np.concatenate(flows), {f: np.concatenate(q) for f,q in quality.items()}, units, days


def derive(region_dir: Path, src: Path, where: Path, index: dict, version: str, provider: str) -> Path:
    """Build in a fresh private directory on the publication filesystem."""
    net = json.loads((src/"reach.json").read_bytes())
    existing = {r["id"]: r for r in index["reaches"]}
    if (net["id"] != provider or not net.get("network")
            or net["now"] != existing[provider]["now"] or net["now"] != existing[canal.REACH]["now"]):
        raise ValueError("wrong or stale canal provider")
    network = Reach(src, index, net)
    cfg = canals.load(region_dir)
    geo, members, area = canal.geometry(cfg, json.loads((region_dir/"canals.json").read_bytes()))
    if not np.isfinite(area).all() or (area <= 0.).any():
        raise ValueError("invalid canal cross section")
    links = [h["outlets"] for h in index["handoffs"]
             if h["from"] == provider and h["to"] == canal.REACH]
    if len(links) != 1:
        raise ValueError("ambiguous canal connection")
    intakes = _intakes(network.geometry, geo, links[0])
    audit = dict(version=version, reach=provider, now=net["now"], geometry_sha256=network.geometry_sha256,
                 slots={e["export"]: at for e,(at,_) in zip(geo["inlets"],intakes,strict=True)},
                 donor="mean of connected channels", unknown_history={})
    t, q, qual, units, days = _records(network, intakes, audit)
    result = canals.write_reach(net, src.name, where, 1, geo, members, area, t, q, qual, units, days,
                                source=audit)
    # Re-open exactly what will be linked. Reject partial days before recording.
    reach = Reach(result, index, json.loads((result/"reach.json").read_bytes()))
    knots = np.concatenate([np.asarray(d.layout.times) for (k,_),d in reach.days.items() if k == "flow"])
    if (not np.array_equal(knots, t[t % canals.STEP_S == 0])
            or len(reach.entry["certainty"]) != len(knots)):
        raise ValueError("unaligned derived canal clock")
    return result
