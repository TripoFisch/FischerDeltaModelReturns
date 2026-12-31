"""Resolve model-specific reach identities and connections before running a rule."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .reach import Reach, Step


def _route(giving: Reach, receiving: Reach, link: dict) -> dict:
    """Describe what a *parcel* can traverse, never infer a hydraulic solve."""
    route = {"from": giving.id, "to": receiving.id, "support": link.get("support", "declared")}
    if link.get("meshes"):
        pairs = giving.mesh.matching_edges(receiving.id, receiving.mesh, giving.id)
        if len(pairs) != link["shared"]:
            raise ValueError("published shared edge count does not match physical topology")
        route.update(kind="mesh-edges", paired_sides=pairs)
    elif "cuts" in link:
        if any(not (0 <= p["element"] < giving.entry["elements"] and 0 <= p["at"] <= 1)
               for p in link["cuts"]):
            raise ValueError("invalid network cut")
        route.update(kind="network-mesh", cuts=len(link["cuts"]), junctions=len(link.get("junctions", [])))
    elif "at_m" in link:
        line = receiving.geometry["elements"]
        if not line or not line[0]["start_m"] <= link["at_m"] <= line[-1]["end_m"]:
            raise ValueError("confluence outside receiving river")
        route.update(kind="river-chainage", at_m=link["at_m"])
    elif "node" in link or "outlets" in link:
        nodes = {p["id"] for p in receiving.geometry["nodes"]}
        if "node" in link:
            if link["node"] not in nodes:
                raise ValueError("missing receiving node")
            route.update(kind="river-junction", node=link["node"])
        else:
            exports = {p["name"] for p in giving.geometry["exports"]}
            if any(x["node"] not in nodes or x["export"] not in exports for x in link["outlets"]):
                raise ValueError("invalid transfer to canal")
            route.update(kind="export-intake")
    else:
        raise ValueError("unrecognized parcel handoff")
    return route


def _reach_description(reach: Reach):
    meta = reach.entry
    geometry = reach.geometry
    source = meta.get("flow_source") or meta.get("maths", {}).get("flow", {}).get("name")
    support = "mesh-node" if reach.mesh else ("channel" if meta.get("network") else "river-element")
    families = {}
    for (name, _), day in reach.days.items():
        info = day.layout
        family = families.setdefault(name, {
            "slot": {"nodes": "junction-then-pool", "links": "pool-link"}.get(name, support),
            "elements": info.elements, "layers": info.layers, "units": {},
            "start_utc_s": info.start, "step_s": info.stride, "samples": 0, "intervals_utc_s": [],
        })
        family["samples"] += info.steps
        family["last_utc_s"] = info.times[-1]
        spans = family["intervals_utc_s"]
        if spans and spans[-1][1] == info.start:
            spans[-1][1] = info.times.stop
        else:
            spans.append([info.start, info.times.stop])
        for col in info.columns:
            if family["units"].setdefault(col.name, col.unit) != col.unit:
                raise ValueError(f"{reach.id}/{name}/{col.name} changes unit between days")
    result = {
        "geometry_sha256": reach.geometry_sha256,
        "vertical_datum": geometry.get("vertical_datum", meta.get("vertical_datum")),
        "carrier": source, "extension_from": meta.get("extension_from"),
        "source_native_through": meta.get("source_native_through"),
        "families": families,
    }
    if reach.mesh:
        result.update(cells=len(reach.mesh.triangles), depth="positive-down-from-local-model-zero")
    return result


class Cycle:
    """A single issued version. Read exactly sampled UTC times, never fill a gap."""
    def __init__(self, source: Path):
        self.root = Path(source)
        self.index = index = json.loads((self.root / "index.json").read_text(encoding="utf8"))
        if index["format"] != "fdmr-flow-field" or index["format_version"][0] != 1:
            raise ValueError("unsupported cycle format")
        self.reaches = {e["id"]: Reach(self.root, index, e) for e in index["reaches"]}
        if not self.reaches or len(self.reaches) != len(index["reaches"]):
            raise ValueError("missing or duplicate reaches")
        self.routes = []
        for h in index.get("handoffs", []):
            if h["from"] not in self.reaches or h["to"] not in self.reaches:
                raise ValueError("handoff refers to an absent reach")
            self.routes.append(_route(self.reaches[h["from"]], self.reaches[h["to"]], h))

    def read(self, reach: str, time: int, group="flow") -> Step:
        return self.reaches[reach].read(time, group)

    def contract(self) -> dict:
        """Return metadata for an index before publication. No fields are copied."""
        return {
            "schema": 1, "version": self.index.get("version"), "mode": "prescribed",
            "id_basis": "geometry-sha256/reach/family/zero-based-slot",
            "transport": "published-parcel-handoffs", "hydraulic_feedback": "none-added",
            "reaches": {name: _reach_description(reach) for name, reach in self.reaches.items()},
            "connections": self.routes,
        }


def canonical_hash(value) -> str:
    b = json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    return hashlib.sha256(b).hexdigest()
