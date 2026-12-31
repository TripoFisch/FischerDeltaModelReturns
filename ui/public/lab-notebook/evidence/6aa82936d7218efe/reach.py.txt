"""One program interface for issued lines, networks and triangular meshes."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .fields import Layout, TRANSPORT, layout
from .mesh import Mesh

GROUPS = {"layers": "layered", "views": "views", "wind": "wind"}


@dataclass(frozen=True)
class Day:
    path: Path
    group: str
    layout: Layout


@dataclass(frozen=True)
class Step:
    """An exact model time, with arrays indexed [layer, slot] in FDF order."""
    reach: Reach
    group: str
    time: int
    fields: dict[str, np.ndarray]

    def water(self):
        if not self.reach.mesh:
            raise ValueError("triangle water columns require a mesh")
        flow = self if self.group == "flow" else self.reach.read(self.time)
        return self.reach.mesh.water(flow.fields["level"][0])

    def sigma_depths(self):
        """Layer interfaces in metres down from the instantaneous surface."""
        meta = self.reach.entry.get("layered", {})
        if self.group != "layers" or meta.get("scheme") != "sigma":
            raise ValueError("no sigma layer support for this sample")
        water = self.water()
        depth = np.where(water.wet, water.depth_m, np.nan)
        return np.asarray(meta["bounds"])[:, None] * depth

    def replacement(self, field, slots, values, *, layer=0) -> Change:
        """Pin a local solver result to this reach, geometry and exact sample."""
        return Change(self.reach.key, self.group, self.time, field, layer, slots, values)


@dataclass(frozen=True)
class Change:
    key: tuple
    group: str
    time: int
    field: str
    layer: int
    slots: np.ndarray
    values: np.ndarray


def prescribed(step: Step):
    """Retain the published codes at every slot, even when a value is missing."""
    return ()


def _family(entry: dict, geom: dict, group: str):
    """Expected array support for a file family. Nodes precede storage pools."""
    count, dims = entry["elements"], entry.get("dims", 1)
    if group == "flow":
        return count, dims, entry.get("layers", 1), entry["fields"]
    if group == "quality":
        return count, dims, 1, entry["quality_fields"]
    if group == "nodes" and entry.get("network"):
        return len(geom["nodes"]) + len(geom.get("pools", [])), 1, 1, []
    if group == "links" and entry.get("network"):
        return len(geom["links"]), 1, 1, []
    if group in GROUPS:
        meta = entry[GROUPS[group]]
        return count, 2 if group == "wind" else 3, len(meta.get("names", [None])), meta["fields"]
    raise ValueError(f"unsupported field family {group}")


def _families(entry, geometry, time):
    """Use the declared dates, including partial daily views and wind."""
    groups = {"flow": time["days"]}
    if entry.get("quality_fields"):
        groups["quality"] = time["days"]
    if entry.get("network"):
        groups["nodes"] = time["days"]
        if geometry.get("links"):
            groups["links"] = time["days"]
    for group, key in GROUPS.items():
        if entry.get(key):
            if entry[key]["file"] != group:
                raise ValueError(f"unrecognized file family for {key}")
            groups[group] = entry[key]["days"]
    return groups


class Reach:
    def __init__(self, root: Path, index: dict, entry: dict):
        self.entry = entry
        self.id = entry["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", self.id):
            raise ValueError("invalid reach name")
        path = root / "geometry" / (self.id + ".json")
        raw = path.read_bytes()
        self.geometry_sha256 = hashlib.sha256(raw).hexdigest()
        self.key = (index["region"], index["cycle"], index.get("version"), self.id, self.geometry_sha256)
        g = self.geometry = json.loads(raw)
        if g["reach"] != self.id:
            raise ValueError("geometry names a different reach")
        self.mesh = Mesh.from_geometry(g) if entry.get("dims") == 2 else None
        n = len(self.mesh.xy) if self.mesh else len(g["elements"])
        if n != entry["elements"] or g["dims"] != entry.get("dims", 1):
            raise ValueError(f"{self.id}: geometry and declared field shape differ")
        if self.mesh and (len(g["lon"]) != n or len(g["lat"]) != n):
            raise ValueError("mesh lon/lat length mismatch")
        if entry.get("network"):
            junctions = {e["id"] for e in g["nodes"]}
            pools = {p["id"] for p in g.get("pools", [])}
            if (len(junctions) != len(g["nodes"]) or len(pools) != len(g.get("pools", []))
                    or any(e["up"] not in junctions or e["down"] not in junctions for e in g["elements"])
                    or any(link["pool"] not in pools or link["node"] not in junctions for link in g.get("links", []))):
                raise ValueError("invalid physical network connectivity")
        layers = entry.get("layered")
        if layers:
            bounds = np.array(layers["bounds"], dtype=float)
            if (bounds.size != len(layers["names"])+1 or not np.all(np.diff(bounds)>0) or
                    (layers["scheme"]=="sigma" and (bounds[0] != 0 or bounds[-1] != 1))):
                raise ValueError("invalid vertical interfaces")
        time = {**index["time"], **entry.get("time", {})}
        self.days = {}
        for group, dates in _families(entry, g, time).items():
            expected = _family(entry, g, group)
            suffix = "" if group == "flow" else "." + group
            previous = None
            if ((group == "flow" and not dates) or dates != sorted(set(dates))
                    or not set(dates).issubset(time["days"])):
                raise ValueError("dates outside reach time axis")
            for date in dates:
                if not re.fullmatch(r"\d{4}-\d\d-\d\d", date):
                    raise ValueError("invalid day")
                path = root / self.id / (date + suffix + ".fdf")
                with path.open("rb") as handle:
                    info = layout(handle)
                actual = {col.name for col in info.columns}
                if (info.reach != self.id + suffix.replace(".", ":")
                        or (info.elements, info.dims, info.layers) != expected[:3]
                        or not set(expected[3]).issubset(actual)):
                    raise ValueError(f"incompatible reach, shape or fields in {path.name} for {self.id}")
                if (info.stride != time["step_s"] or
                        any(datetime.fromtimestamp(t, timezone.utc).date().isoformat()!=date
                            for t in (info.start, info.times[-1]))):
                    raise ValueError(f"invalid date or step in {path.name}")
                if group != "flow":
                    carrier = self.days["flow", date].layout.times
                    # Wind follows its own forcing horizon and can stop partway
                    # through a carrier day. Never fill or shift its missing tail.
                    wind_subset = group == "wind" and info.start in carrier and info.times[-1] in carrier
                    if info.times != carrier and not wind_subset:
                        raise ValueError(f"misaligned field group {path.name}")
                elif previous:
                    if previous.times.stop != info.start or previous.version != info.version:
                        raise ValueError("gap, overlap or carrier version change")
                else:
                    declared = datetime.fromisoformat(time["start"])
                    if declared.tzinfo is None or declared.timestamp() != info.start:
                        raise ValueError("carrier starts at a different time from the index")
                self.days[group, date] = Day(path, group, info)
                previous = info
        if {d.path for d in self.days.values()} != set((root/self.id).glob("*.fdf")):
            raise ValueError(f"{self.id}: unrecognized FDF files")

    def read(self, time: int, group="flow") -> Step:
        date = datetime.fromtimestamp(time, timezone.utc).date().isoformat()
        day = self.days.get((group, date))
        if not day or time not in day.layout.times:
            raise KeyError(f"{self.id}/{group}: no sample at {time}")
        fields = day.layout.frame(day.path.read_bytes(), day.layout.times.index(time))
        return Step(self, group, time, fields)

    def _apply(self, step: Step, day: Day, change: Change, output, occupied):
        if (change.key, change.time, change.group) != (self.key, step.time, step.group):
            raise ValueError("change belongs to another geometry, model or time")
        source = self.entry.get("source_fields", {}).values()
        if (change.field in TRANSPORT | {"depth", "level", "area"} or change.field.endswith("_source")
                or change.field in source or (day.layout.version == 2 and change.field in ("u", "v"))):
            raise ValueError("carrier depth, transport correction or source record is protected")
        if step.group in ("nodes", "links", "wind"):
            raise ValueError("junction, link and wind forcing are prescribed")
        slots = np.asarray(change.slots)
        values = np.asarray(change.values)
        info = day.layout
        if (slots.ndim != 1 or not slots.size or slots.dtype.kind not in "iu"
                or slots.min()<0 or slots.max()>=info.elements or len(np.unique(slots))!=len(slots)
                or values.shape != slots.shape or values.dtype.kind not in "iuf"
                or not isinstance(change.layer, int) or not 0 <= change.layer < info.layers):
            raise ValueError("invalid replacement slots, layer or shape")
        key = change.field, change.layer
        taken = occupied.setdefault(key, set())
        if taken.intersection(slots):
            raise ValueError("overlapping local edits")
        taken.update(slots)
        if self.mesh and not step.water().wet[slots].all():
            raise ValueError("cannot change dry or unsupported mesh nodes")
        if not self.mesh and step.group in ("flow", "quality"):
            carrier = step if step.group == "flow" else self.read(step.time)
            area = carrier.fields.get("area")
            if area is None or not (area[0, slots] > 0).all():
                raise ValueError("cannot change dry or unsupported channel elements")
        original = step.fields[change.field][change.layer, slots]
        if not np.isfinite(original).all() or (np.abs(values.astype(float)) > np.finfo(np.float32).max).any():
            raise ValueError("missing sample or value outside float range")
        values = values.astype(np.float32)
        col = info.column(change.field)
        selected = values != original
        codes = col.encode(values[selected])
        info.raw(output, col)[info.times.index(step.time), change.layer, slots[selected]] = codes

    def run_day(self, date: str, group="flow", rule=prescribed) -> bytes:
        """Apply a rule to each exact sample. Return browser-ready bytes.

        A rule sees prescribed, immutable input. It can keep its own state
        between steps. No mutation of a stored source or sibling is possible
        through the field interface. Unchanged values bypass requantization.
        """
        day = self.days[group, date]
        raw = day.path.read_bytes()
        output = None
        for i, t in enumerate(day.layout.times):
            frame = day.layout.frame(raw, i)
            if day.layout.version == 2:
                for name in TRANSPORT | {"u", "v", "level"}:
                    if not np.isfinite(frame[name]).all():
                        raise ValueError("nonfinite compatible transport coefficient")
            step = Step(self, group, t, frame)
            occupied = {}
            for change in rule(step):
                if output is None:
                    output = bytearray(raw)
                self._apply(step, day, change, output, occupied)
        return raw if output is None else bytes(output)
