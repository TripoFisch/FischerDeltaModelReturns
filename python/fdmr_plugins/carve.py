"""Part of a block (#178): its own values, and carving it out as a block of
its own, with the interfaces made where it is cut (docs/contract.md,
section 9, "Carving"). Standard library only: the contract checker (tools/check_contract.py)
loads this file by its path, as it loads the maths register.

**Parts.** A part is named by a selection, the same in a what-if, the
region's files and the editor:

- `{"channels": ["lek", "noord"]}`: channels of a network block by their ids
  (an open-data network's ids in its `<network>.toml`, DWR's channel numbers
  in the Delta);
- `{"stretch": {"from_m": 20000, "to_m": 45000}}`: a stretch of a river
  reach by its chainage, m from the reach's top.

**A part's own values** (`PART_VALUES`): Manning's n for a network's
channels, set; and a dispersion factor, times the block's own, for a
network's channels (the exchange flow's dispersion length: our transport
block's, or DWR's per channel for QUAL) or a river's stretch (its
longitudinal dispersion coefficient). A region keeps them in
`regions/<id>/parts.toml`, one `[[part]]` table each, in order: a later one
sets over an earlier one, and factors multiply.

**Carving.** A carved block is a descriptor of its own,
`regions/<id>/blocks/<new id>.toml`, with `carved_from` its parent block,
`[block.parts]` the selection it takes, its own values, and a port at each
cut: where a selected channel meets one left in the parent (at a junction),
or where the stretch begins and ends (at a place along the river). The
parent gets the matching port at each cut; nothing else of it changes. Both
sides of a cut are `shares`: our solvers take the carved part in the same
system as the rest (one matrix, as Delft3D-FM and SCHISM join their parts),
so there is no lag or reflection at the seam and nothing to iterate. A
carved block's laws are its parent's: no solver of ours takes a law of its
own for part of the water it solves yet (a two-layer wedge block is #179's),
so a carve naming another law is refused, with that reason.
"""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

# A part's own values: unit, the range a what-if may set, how it combines with the block's own, the block types taking it.
PART_VALUES = {
    "manning": {"unit": "s/m^(1/3)", "min": 0.005, "max": 0.2, "how": "set", "types": ("tidal-network",),
                "what": "Manning's n of each channel"},
    "dispersion_factor": {"unit": "1", "min": 0.05, "max": 20.0, "how": "times", "types": ("tidal-network", "river-reach"),
                          "what": "the block's dispersion times this: a network channel's dispersion length, a river "
                                  "stretch's longitudinal dispersion coefficient"},
}
ID = re.compile(r"^[a-z][a-z0-9_-]{0,47}$")
PARTS_FILE = "parts.toml"


@dataclass(frozen=True)
class Selection:
    channels: tuple[str, ...] = ()
    stretch: tuple[float, float] | None = None

    @property
    def kind(self) -> str:
        return "stretch" if self.stretch else "channels"

    def as_dict(self) -> dict:
        if self.stretch:
            return {"stretch": {"from_m": self.stretch[0], "to_m": self.stretch[1]}}
        return {"channels": list(self.channels)}

    def text(self) -> str:
        if self.stretch:
            return f"{self.stretch[0] / 1000:g}-{self.stretch[1] / 1000:g} km"
        return ("channel " if len(self.channels) == 1 else "channels ") + ", ".join(self.channels)


def selection(raw) -> Selection | str:
    """A selection from a what-if or a file, or what is wrong with it."""
    if not isinstance(raw, dict):
        return "parts must be {\"channels\": [...]} or {\"stretch\": {\"from_m\", \"to_m\"}}"
    if "channels" in raw and "stretch" not in raw:
        ch = raw["channels"]
        if not isinstance(ch, list) or not ch or len(ch) > 500 or not all(isinstance(c, (str, int)) and not isinstance(c, bool) for c in ch):
            return "channels must be a list of 1 to 500 channel ids"
        ids = tuple(dict.fromkeys(str(c) for c in ch))
        if any(not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", c) for c in ids):
            return "a channel id is letters, digits, '_', '.' or '-'"
        return Selection(channels=ids)
    if "stretch" in raw and "channels" not in raw:
        s = raw["stretch"]
        a, b = (s.get("from_m"), s.get("to_m")) if isinstance(s, dict) else (None, None)
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b)) or not 0 <= a < b:
            return "a stretch is {from_m, to_m}, from 0 up, to_m past from_m"
        return Selection(stretch=(float(a), float(b)))
    return "parts name either channels or a stretch"


def value_problem(name: str, v, block_type: str | None) -> str | None:
    """What is wrong with a part's value, if anything."""
    spec = PART_VALUES.get(name)
    if spec is None:
        return f"{name!r} is not a part's value ({', '.join(PART_VALUES)})"
    if block_type is not None and block_type not in spec["types"]:
        return f"a {block_type} block's part takes no {name} ({', '.join(spec['types'])} do)"
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not spec["min"] <= v <= spec["max"]:
        return f"{name} must be a number from {spec['min']:g} to {spec['max']:g}"
    return None


# --- The water a block covers: its channels and where they meet -------------------------------------

@dataclass
class Topology:
    """A network's channels (id -> (up, down) junctions) and where each junction is (lon, lat), or a river's length."""

    channels: dict[str, tuple[str, str]]
    places: dict[str, tuple[float, float]]
    length_m: float | None = None
    river: bool = False


def _toml(p: Path) -> dict:
    return tomllib.loads(p.read_text(encoding="utf-8"))


def reach_of(region_dir: Path, reach: str) -> dict | None:
    p = Path(region_dir) / "region.toml"
    return next((r for r in _toml(p).get("reaches", []) if r.get("id") == reach), None) if p.exists() else None


def topology(region_dir: Path, reach: str, geometry: dict | None = None) -> Topology | None:
    """A reach's water as parts: an open-data network from its `<network>.toml`;
    any other network or river from its published geometry (docs/format.md,
    "Reach geometry"), where given. None where neither is to hand (the Delta's
    channels are DWR's, read on the runner)."""
    r = reach_of(region_dir, reach)
    if r is None:
        return None
    if r.get("network") and (Path(region_dir) / f"{r['network']}.toml").exists():
        cfg = _toml(Path(region_dir) / f"{r['network']}.toml")
        return Topology({c["id"]: (c["from"], c["to"]) for c in cfg.get("channels", [])},
                        {j["id"]: (j["lon"], j["lat"]) for j in cfg.get("junctions", []) if "lon" in j})
    if geometry is None:
        return None
    if geometry.get("network") or "nodes" in geometry:
        name = {n["id"]: str(n.get("name", n["id"])) for n in geometry.get("nodes", [])}
        return Topology({str(e.get("name", e["id"])): (name.get(e["up"], str(e["up"])), name.get(e["down"], str(e["down"])))
                         for e in geometry.get("elements", [])},
                        {name[n["id"]]: (n["lon"], n["lat"]) for n in geometry.get("nodes", [])})
    els = geometry.get("elements", [])
    return Topology({}, {}, length_m=float(els[-1]["end_m"]) if els else None, river=True)


def selection_problems(topo: Topology | None, sel: Selection, river: bool) -> list[str]:
    """Whether the selection is of this kind of water, and (where the water is known) there."""
    if river and not sel.stretch:
        return ["a river reach's part is a stretch, {from_m, to_m}"]
    if not river and sel.stretch:
        return ["a network's part is a list of its channels"]
    if topo is None:
        return []
    if sel.stretch:
        if topo.length_m is not None and sel.stretch[1] > topo.length_m + 1.0:
            return [f"the stretch ends at {sel.stretch[1]:g} m, past the reach's end at {topo.length_m:.0f} m"]
        return []
    missing = [c for c in sel.channels if c not in topo.channels]
    return [f"no channel {', '.join(missing)} in the block"] if missing else []


def cuts(topo: Topology | None, sel: Selection) -> list[str] | None:
    """Where the part meets the rest of its parent: each junction shared by a
    selected channel and one left in the parent, in the order met; or the
    stretch's ends that are not the reach's own (their chainage in m, as
    text). None where the network is not known."""
    if sel.stretch:
        a, b = sel.stretch
        end = topo.length_m if topo is not None else None
        return [f"{x:g}" for x in (a, b) if (x > 0 if x == a else (end is None or x < end - 1.0))]
    if topo is None:
        return None
    inside = {n for c in sel.channels if c in topo.channels for n in topo.channels[c]}
    outside = {n for c, ends in topo.channels.items() if c not in sel.channels for n in ends}
    return [n for n in dict.fromkeys(n for c in sel.channels if c in topo.channels for n in topo.channels[c]) if n in inside & outside]


def cut_quantities(block_type: str, laws: dict) -> list[str]:
    """What crosses a cut, by what the parent computes: the water, and what its laws carry on it."""
    out = ["discharge"] if block_type == "river-reach" else ["discharge", "level"]
    for q, processes in (("salinity", ("salinity",)), ("temperature", ("temperature",)), ("ssc", ("sediment",)),
                         ("parcels", ("particles",))):
        if any(p in laws for p in processes):
            out.append(q)
    return out


# --- Writing ------------------------------------------------------------------------------------------

def tv(v) -> str:
    """A value in TOML."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(float(f"{v:.12g}")) if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(tv(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k if re.fullmatch(r'[A-Za-z0-9_-]+', k) else json.dumps(k)} = {tv(x)}" for k, x in v.items()) + " }"
    raise ValueError(f"cannot write {v!r} in TOML")


def part_table(block: str, sel: Selection, values: dict, source, note: str = "") -> str:
    """One [[part]] of parts.toml."""
    lines = ["", "[[part]]", f"block = {tv(block)}"]
    lines += [f"channels = {tv(list(sel.channels))}"] if sel.channels else [f"stretch = {tv({'from_m': sel.stretch[0], 'to_m': sel.stretch[1]})}"]
    for k, v in values.items():
        lines.append(f"{k} = {tv({'value': v, 'unit': PART_VALUES[k]['unit'], 'source': source})}")
    if note:
        lines.append(f"note = {tv(note)}")
    return "\n".join(lines) + "\n"


def add_part(region_dir: Path, block: str, sel: Selection, values: dict, source, note: str = "") -> None:
    """Append a part's values to the region's parts.toml."""
    p = Path(region_dir) / PARTS_FILE
    head = "" if p.exists() else ("# Values for part of a block (#178; fdmr_plugins.carve): each [[part]] names its block, its\n"
                                  "# channels or stretch, and its values, each with its source. A later one sets over an earlier.\n")
    text = (p.read_text(encoding="utf-8") if p.exists() else head) + part_table(block, sel, values, source, note)
    tomllib.loads(text)
    p.write_text(text, encoding="utf-8")


def _port(pid: str, joins: str, place, quantities: list[str], note: str) -> str:
    lines = ["", "[[block.port]]", f"id = {tv(pid)}", 'kind = "cut"', f"joins = {tv(joins)}", 'role = "shares"']
    if place is not None:
        lines.append(f"where = {tv([round(place[0], 6), round(place[1], 6)])}")
    lines += ['layers = { scheme = "single" }', f"quantities = {tv(quantities)}", f"note = {tv(note)}"]
    return "\n".join(lines) + "\n"


@dataclass
class Carved:
    """A carve made: the new descriptor's text, what is added to the parent's, and the cuts."""

    descriptor: str
    parent_ports: str
    cuts: list[str]


def carve(parent: dict, new_id: str, sel: Selection, values: dict, source, topo: Topology | None,
          name: str = "", note: str = "") -> Carved:
    """The descriptor of a block carved out of `parent` (a parsed descriptor),
    and the ports its parent gains. Raises ValueError for a carve that cannot
    be made."""
    b = parent["block"]
    if not ID.match(new_id):
        raise ValueError(f"{new_id!r} is not a block id (small letters, digits, '_' or '-', from a letter)")
    if b.get("carved_from"):
        raise ValueError(f"{b['id']} is carved itself: carve from {b['carved_from']} instead")
    river = b.get("type") == "river-reach"
    if b.get("type") not in ("tidal-network", "river-reach"):
        raise ValueError(f"a {b.get('type')} block cannot be carved yet: networks' channels and rivers' stretches can")
    problems = selection_problems(topo, sel, river)
    for k, v in values.items():
        if (w := value_problem(k, v, b["type"])) is not None:
            problems.append(w)
    if sel.channels and topo is not None and set(sel.channels) >= set(topo.channels):
        problems.append("the part is the whole block: change the block's own values instead")
    if problems:
        raise ValueError("; ".join(problems))
    where = cuts(topo, sel)
    if where is None:
        raise ValueError(f"{b['id']}'s channels are not known here, so its cuts cannot be found")
    if not where:
        raise ValueError("the part does not meet the rest of its block anywhere: nothing to cut")
    laws = dict(b.get("laws", {}))
    qs = cut_quantities(b["type"], laws)
    pid = b["id"]
    at = ", ".join((f"{float(c) / 1000:g} km" for c in where)) + " along the river" if river else "junction " + ", ".join(where)
    head = [f"# Carved out of {pid} (#178): {sel.text()}, a block of its own with its own values,",
            f"# cut at {at}. Both sides of each cut",
            "# solve together (shares): the same solver takes both, so nothing lags or reflects at the seam.",
            "", "[block]", f"id = {tv(new_id)}", f"type = {tv(b['type'])}", f"contract = {tv(b['contract'])}",
            f"dims = {tv(b['dims'])}"]
    if "reach" in b:
        head.append(f"reach = {tv(b['reach'])}")
    head.append(f"carved_from = {tv(pid)}")
    if name:
        head.append(f"name = {tv(name)}")
    if note:
        head.append(f"note = {tv(note)}")
    head += ["", "[block.parts]"]
    head += [f"channels = {tv(list(sel.channels))}"] if sel.channels else [f"stretch = {tv({'from_m': sel.stretch[0], 'to_m': sel.stretch[1]})}"]
    head += ["", "[block.laws]"] + [f"{k if re.fullmatch(r'[A-Za-z0-9_-]+', k) else json.dumps(k)} = {tv(v)}" for k, v in laws.items()]
    head += ["", "[block.values]"]
    for k, v in values.items():
        head.append(f"{k} = {tv({'value': v, 'unit': PART_VALUES[k]['unit'], 'source': source})}")
    text = "\n".join(head) + "\n"
    added = ""
    for c in where:
        place = topo.places.get(c) if topo is not None else None
        here = f"{float(c) / 1000:g} km along {b.get('reach', pid)}" if river else f"junction {c}"
        text += _port(c, f"{pid}:cut:{new_id}@{c}", place, qs, f"Cut from {pid} at {here}: shares, one system with {pid}.")
        added += _port(f"{new_id}@{c}", f"{new_id}:cut:{c}", place, qs, f"Where {new_id} was carved out (#178), at {here}: shares.")
    tomllib.loads(text)
    return Carved(text, added, where)


def write_carve(region_dir: Path, parent_id: str, new_id: str, sel: Selection, values: dict, source,
                geometry: dict | None = None, name: str = "", note: str = "") -> Carved:
    """Carve a part out of a block in the region's files (the descriptor
    written, its parent's ports added). Raises ValueError for one that cannot
    be made, with nothing written."""
    blocks = Path(region_dir) / "blocks"
    pfile, nfile = blocks / f"{parent_id}.toml", blocks / f"{new_id}.toml"
    if not pfile.exists():
        raise ValueError(f"no block {parent_id}")
    if nfile.exists():
        raise ValueError(f"a block {new_id} is there already")
    parent = _toml(pfile)
    taken = [c for c in carved_parts(region_dir, parent_id) if c[1].channels and set(c[1].channels) & set(sel.channels)
             or c[1].stretch and sel.stretch and c[1].stretch[0] < sel.stretch[1] and sel.stretch[0] < c[1].stretch[1]]
    if taken:
        raise ValueError(f"the part overlaps {', '.join(t[0] for t in taken)}, carved already: blocks do not overlap")
    topo = topology(region_dir, parent["block"].get("reach", ""), geometry)
    made = carve(parent, new_id, sel, values, source, topo, name, note)
    nfile.write_text(made.descriptor, encoding="utf-8")
    ptext = pfile.read_text(encoding="utf-8").rstrip("\n") + "\n" + made.parent_ports
    tomllib.loads(ptext)
    pfile.write_text(ptext, encoding="utf-8")
    return made


# --- Reading: each part's values, for the runners ------------------------------------------------------

@dataclass(frozen=True)
class Override:
    block: str  # the block whose water it is (a carved block's parent)
    sel: Selection
    name: str
    value: float
    by: str  # where it is from: "parts.toml" or the carved block's id


def carved_parts(region_dir: Path, parent: str | None = None) -> list[tuple[str, Selection, dict]]:
    """Every carved block in the region (of `parent`, if given): (id, its selection, its descriptor's block table)."""
    out = []
    for f in sorted((Path(region_dir) / "blocks").glob("*.toml")):
        b = _toml(f).get("block", {})
        if not b.get("carved_from") or (parent and b["carved_from"] != parent):
            continue
        s = selection(b.get("parts", {}))
        if isinstance(s, Selection):
            out.append((b.get("id", f.stem), s, b))
    return out


def _v(x):
    return x["value"] if isinstance(x, dict) and "value" in x else x


def overrides(region_dir: Path) -> list[Override]:
    """Every part's own value in the region, in the order they apply: parts.toml's, then the carved blocks'."""
    out = []
    p = Path(region_dir) / PARTS_FILE
    for t in _toml(p).get("part", []) if p.exists() else []:
        s = selection({k: t[k] for k in ("channels", "stretch") if k in t})
        if not isinstance(s, Selection):
            raise ValueError(f"{PARTS_FILE}: {t.get('block')}: {s}")
        for k in PART_VALUES:
            if k in t:
                out.append(Override(t["block"], s, k, float(_v(t[k])), PARTS_FILE))
    for cid, s, b in carved_parts(region_dir):
        for k, v in b.get("values", {}).items():
            if k in PART_VALUES:
                out.append(Override(b["carved_from"], s, k, float(_v(v)), cid))
    return out


def reach_of_network(region_dir: Path, network: str) -> str | None:
    """The reach whose network file this is (None for a network with no region.toml beside it)."""
    p = Path(region_dir) / "region.toml"
    return next((r["id"] for r in _toml(p).get("reaches", []) if r.get("network") == network), None) if p.exists() else None


def block_of_reach(region_dir: Path, reach: str) -> str | None:
    """The block (not a carved one) whose reach this is."""
    for f in sorted((Path(region_dir) / "blocks").glob("*.toml")):
        b = _toml(f).get("block", {})
        if b.get("reach") == reach and not b.get("carved_from"):
            return b.get("id", f.stem)
    return None


def channel_values(region_dir: Path, reach: str) -> dict[str, dict[str, float]]:
    """Each channel of a network reach that has values of its own: id ->
    {"manning": n set, "dispersion_factor": the product}. Empty where none."""
    block = block_of_reach(region_dir, reach)
    out: dict[str, dict[str, float]] = {}
    if block is None:
        return out
    for o in overrides(region_dir):
        if o.block != block or not o.sel.channels:
            continue
        for c in o.sel.channels:
            v = out.setdefault(c, {})
            v[o.name] = v.get(o.name, 1.0) * o.value if PART_VALUES[o.name]["how"] == "times" else o.value
    return out


def stretch_factors(region_dir: Path, reach: str) -> list[tuple[float, float, float]]:
    """A river reach's stretches with a dispersion factor of their own: (from_m, to_m, factor), in order."""
    block = block_of_reach(region_dir, reach)
    return [(o.sel.stretch[0], o.sel.stretch[1], o.value) for o in overrides(region_dir)
            if o.block == block and o.sel.stretch and o.name == "dispersion_factor"]


def element_factors(starts_ends: list[tuple[float, float]], stretches: list[tuple[float, float, float]]) -> list[float]:
    """Each river element's dispersion factor: the product of the stretches
    holding its middle (an element is wholly in a stretch or out of it)."""
    out = []
    for a, b in starts_ends:
        mid, f = (a + b) / 2, 1.0
        for s0, s1, k in stretches:
            if s0 <= mid < s1:
                f *= k
        out.append(f)
    return out
