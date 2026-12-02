"""Check the block descriptors against the block contract (docs/contract.md,
issue #119), and write the blocks page's data from them.

Every block that runs has a descriptor, regions/<region>/blocks/<block id>.toml
(docs/contract.md, section 1). This tool fails if:
  - a descriptor's contract version, block type, dims, layer scheme, role or
    vertical profile is not one docs/contract.md defines;
  - a port carries a quantity that is not in contract/quantities.toml (or in
    an extension's own registry, contract/x-<name>.toml);
  - a law is in neither the maths register (python/fdmr_plugins/registry.py)
    nor this tool's short list of external models, or is not registered for
    the process it is named for, or differs from the region's own choice;
  - a value has no source, or its source is neither a `ref:` key in
    references.toml nor a file that exists, or it points at a file or a place
    in a file that does not exist;
  - a port's layers are malformed: a sigma scheme's `n` not a whole number
    above 0, or its `bounds` not rising from 0 (the surface) to 1 (the bed);
    or its `remap` is not a law of the maths register's layer-remap part;
  - a joined port's other side is missing or does not point back, or the two
    disagree: normals not opposite, roles not complementary (takes-level with
    takes-flow, or both shares), layer schemes not the same without a
    remapping law named on either side (and, where one side is single-layer,
    its block's laws.vertical, the profile that spreads it), or a quantity
    only one side has without the source that supplies it (`supplied`);
  - a region with descriptors has a reach (region.toml [[reaches]]) with no
    block, or a handoff (region.toml [[handoffs]]) no port carries;
  - a carved block (#178, `carved_from`; python/fdmr_plugins/carve.py) is not
    its parent's type or reach, names a law its parent does not (no solver
    takes a law of its own for part of its water yet), has a value that is
    not a part's, takes parts its parent does not have or another carved
    block takes too, or its cuts and its parent's ports at them do not
    match where the part meets the rest of its parent (where the parent's
    channels are in the region's files: an open-data network);
  - the region's parts.toml (a part's own values, #178) names a block that
    is not there, a value that is not a part's, or a part not in the block.

It writes ui/public/blocks.json, which the model editor (ui/editor/) shows.

Usage:
  python tools/check_contract.py           check every descriptor
  python tools/check_contract.py --check   also fail if ui/public/blocks.json is out of date
  python tools/check_contract.py --write   check, and write ui/public/blocks.json

Standard library only.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ui" / "public" / "blocks.json"

# Laws that are another party's model, run as it is. Accepted beside the maths
# register; each is in the register too where we wrap it, and the blocks page
# marks them as external models.
EXTERNAL_MODELS = {
    "dsm2-hydro": "California DWR's DSM2 HYDRO",
    "dsm2-qual-ec": "California DWR's DSM2 QUAL",
    "dsm2-qual-heat": "California DWR's DSM2 QUAL",
    "gtm-cohesive-settled-bed": "California DWR's DSM2 GTM, with FDMR's sediment patch",
    "noaa-fvcom-forecast": "NOAA's SFBOFS (FVCOM)",
    "noaa-roms-forecast": "NOAA's WCOFS (ROMS)",
}

# A reach's kind (region.toml) and the block type it is (docs/contract.md, section 6).
KIND_TYPE = {
    "river-routing": "river-reach",
    "1d-tidal-network": "tidal-network",
    "2d-field": "bay",
    "coastal-field": "shelf",
    "canal-network": "canal",
}

# Which role a boundary's port takes: a tide gives the level, a gauge the flow;
# where water leaves the model nothing is handed back.
BOUNDARY_ROLE = {"tide": "takes-level", "inflow": "takes-flow", "outflow": "takes-level"}

WHERE_TOLERANCE_M = 1000.0


def section(md: str, n: int) -> str:
    """The text of docs/contract.md's section n."""
    m = re.search(rf"(?ms)^## {n}\. .*?(?=^## \d+\. |\Z)", md)
    return m.group(0) if m else ""


def dims_of(cell: str) -> set[int]:
    return {int(d) for d in re.findall(r"\d", cell)}


class Contract:
    """What docs/contract.md and contract/*.toml define."""

    def __init__(self, root: Path):
        md = (root / "docs" / "contract.md").read_text(encoding="utf-8")
        reg = tomllib.loads((root / "contract" / "quantities.toml").read_text(encoding="utf-8"))
        head = re.search(r"(?m)^# .*version (\d+\.\d+)", md)
        self.versions = {reg["contract"]} | ({head.group(1)} if head else set())
        self.quantities: dict[str, dict] = dict(reg["quantity"])
        self.families = {q["family"].split(":")[0]: name for name, q in self.quantities.items() if "family" in q}
        for f in sorted((root / "contract").glob("x-*.toml")):
            for name, q in tomllib.loads(f.read_text(encoding="utf-8")).get("quantity", {}).items():
                self.quantities[f"{f.stem}.{name}"] = q
        self.types = {m.group(1): dims_of(m.group(2))
                      for m in re.finditer(r"(?m)^\| `([a-z0-9-]+)` \| ([^|]+) \|", section(md, 6))}
        self.roles = set(re.findall(r"(?m)^\| `([a-z-]+)` \|", section(md, 4)))
        s3 = section(md, 3)
        self.schemes = set(re.findall(r'scheme = "([a-z-]+)"', s3))
        self.profiles = set(re.findall(r"(?m)^\s+- `([a-z-]+)`:", s3))
        self.boundaries = set(re.findall(r"`boundary:([a-z]+)", section(md, 2)))

    def known_quantity(self, q: str) -> bool:
        return q in self.quantities or q.split(":")[0] in self.families


def load_carve(root: Path):
    """fdmr_plugins.carve (parts and carving, #178), loaded from its file alone (standard library only)."""
    path = root / "python" / "fdmr_plugins" / "carve.py"
    spec = importlib.util.spec_from_file_location("fdmr_carve", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_register(root: Path):
    """The maths register, loaded from its file alone (it needs only the standard library)."""
    path = root / "python" / "fdmr_plugins" / "registry.py"
    spec = importlib.util.spec_from_file_location("fdmr_maths_register", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses looks its module up while building the classes
    spec.loader.exec_module(mod)
    return mod.REGISTER


def resolve(data, at: str):
    """A place in a parsed TOML file: dotted keys, where `name[k=v,k2=v2]`
    picks the tables of an array whose fields match (one match gives that
    table, several a list). Raises KeyError if nothing is there."""
    cur = data
    for part in at.split("."):
        m = re.fullmatch(r"([A-Za-z0-9_-]+)(?:\[(.*)\])?", part)
        if not m:
            raise KeyError(part)
        key, sel = m.groups()
        items = cur if isinstance(cur, list) else [cur]
        nxt = []
        for item in items:
            if not isinstance(item, dict) or key not in item:
                raise KeyError(part)
            nxt.append(item[key])
        cur = nxt[0] if len(nxt) == 1 else nxt
        if sel:
            want = dict(kv.split("=", 1) for kv in sel.split(","))
            rows = [r for r in (cur if isinstance(cur, list) else [cur])
                    if isinstance(r, dict) and all(str(r.get(k)) == v for k, v in want.items())]
            if not rows:
                raise KeyError(part)
            cur = rows[0] if len(rows) == 1 else rows
    return cur


def distance_m(a, b) -> float:
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * k, a[1] - b[1]) * 111_195.0


def as_list(x) -> list:
    return x if isinstance(x, list) else [x]


SHOWN_CHARS = 240  # a value longer than this, written out, is shown as a summary and its place in the file


def shown_value(v) -> dict:
    """A value as the page shows it: itself if short, else how many entries and their names."""
    if len(json.dumps(v, ensure_ascii=False)) <= SHOWN_CHARS:
        return {"value": v}
    if isinstance(v, list):
        names = [str(e.get("name") or e.get("id") or e.get("site") or "") for e in v if isinstance(e, dict)]
        named = ", ".join(n for n in names if n)
        return {"summary": f"{len(v)} entries" + (f": {named}" if named else "")}
    if isinstance(v, dict):
        return {"summary": f"{len(v)} entries: " + ", ".join(v)}
    return {"summary": str(v)[:SHOWN_CHARS] + " ..."}


class Checker:
    def __init__(self, root: Path = ROOT, whatif: bool = False):
        self.root = root
        self.whatif = whatif  # a what-if's copy of a region (fdmr_runner.whatif): its own values' source is the what-if
        self.carve = load_carve(root)
        self.c = Contract(root)
        self.register = load_register(root)
        self.refs = tomllib.loads((root / "references.toml").read_text(encoding="utf-8"))
        self.problems: list[str] = []
        self.names = {m.name: (kind, part, m) for kind, parts in self.register.items() for part, impls in parts.items() for m in impls}
        self.parts = {part for parts in self.register.values() for part in parts}
        self.used_laws: dict[str, dict] = {}  # each law a descriptor names, once, for the page

    def bad(self, where: str, what: str) -> None:
        self.problems.append(f"{where}: {what}")

    # --- sources and values -------------------------------------------------

    def path(self, region_dir: Path, p: str) -> Path | None:
        for base in (region_dir, self.root):
            if (base / p).exists():
                return base / p
        return None

    def shown(self, region_dir: Path, s):
        """A source as the page shows it: a ref: key as it is, a file by its path in the repository."""
        p = self.path(region_dir, s) if isinstance(s, str) and not s.startswith(("ref:", "boundary:")) else None
        return self.rel(p) if p else s

    def rel(self, p: Path) -> str:
        """A path as the page shows it: in the repository, else as it is (a what-if's copy)."""
        try:
            return p.resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()

    def source_ok(self, where: str, region_dir: Path, s) -> None:
        if self.whatif and isinstance(s, str) and s.startswith("what-if"):
            return
        if not isinstance(s, str) or not s:
            self.bad(where, f"source {s!r} is not a ref: key or a file")
        elif s.startswith("ref:"):
            if s[4:] not in self.refs:
                self.bad(where, f"{s} is not in references.toml")
        elif self.path(region_dir, s) is None:
            self.bad(where, f"source {s!r} is not a ref: key or a file that exists")

    def value(self, where: str, region_dir: Path, name: str, v) -> dict:
        out = {"name": name}
        if not isinstance(v, dict):
            self.bad(where, f"value {name} is not a table with its source")
            return out
        if "source" not in v:
            self.bad(where, f"value {name} has no source")
        for s in as_list(v.get("source", [])):
            self.source_ok(f"{where} value {name}", region_dir, s)
        out["sources"] = [self.shown(region_dir, s) for s in as_list(v.get("source", []))]
        for k in ("unit", "note"):
            if k in v:
                out[k] = v[k]
        if "value" in v:
            out.update(shown_value(v["value"]))
        elif "file" in v:
            p = self.path(region_dir, v["file"])
            out["file"] = (self.rel(p) if p else v["file"])
            if p is None:
                self.bad(where, f"value {name}: file {v['file']} does not exist")
            elif "at" in v:
                out["at"] = v["at"]
                try:
                    out.update(shown_value(resolve(tomllib.loads(p.read_text(encoding="utf-8")), v["at"])))
                except (KeyError, tomllib.TOMLDecodeError):
                    self.bad(where, f"value {name}: {v['at']} is not in {v['file']}")
        else:
            self.bad(where, f"value {name} gives neither a value nor a file")
        return out

    # --- laws ----------------------------------------------------------------

    def laws(self, where: str, laws: dict, kind: str | None, chosen: dict) -> list[dict]:
        out = []
        for process, name in laws.items():
            row = {"process": process, "name": name}
            if process == "vertical":
                row["profile"] = True
                if name not in self.c.profiles:
                    self.bad(where, f"laws.vertical {name!r} is not a profile docs/contract.md section 3 lists")
            elif process.startswith("x-") or str(name).startswith("x-"):
                if not re.fullmatch(r"x-[a-z0-9]+\.[a-z0-9_-]+", process if process.startswith("x-") else name):
                    self.bad(where, f"law {process} = {name!r}: an extension is named x-<name>.<thing>")
                row["extension"] = True
            elif name in self.names:
                k, part, m = self.names[name]
                self.used_laws[name] = {"kind": k, "what": m.what, "source": m.source,
                                        "refs": re.findall(r"\bref:([a-z][a-z0-9_]*)", m.source)}
                if part != process:
                    self.bad(where, f"law {name!r} is registered for {part!r}, not {process!r}")
                elif kind and k not in (kind, "all"):
                    self.bad(where, f"law {name!r} is registered for {k!r} water, not this block's {kind!r}")
            elif name not in EXTERNAL_MODELS:
                self.bad(where, f"law {process} = {name!r} is in neither the maths register nor the external models")
            if name in EXTERNAL_MODELS:
                self.used_laws.setdefault(name, {})["external"] = EXTERNAL_MODELS[name]
            if process not in self.parts and process != "vertical" and not process.startswith("x-"):
                self.bad(where, f"process {process!r} is no part in the maths register")
            out.append(row)
        for part, name in (chosen or {}).items():
            if laws.get(part) != name:
                self.bad(where, f"region.toml chooses {part} = {name!r}; the descriptor says {laws.get(part)!r}")
        return out

    # --- ports ---------------------------------------------------------------

    def boundary(self, where: str, ref: str) -> bool:
        """A well-formed boundary reference (boundary:<kind>:<site>, or boundary:atmosphere)."""
        parts = ref.split(":", 2)
        if parts[0] != "boundary":
            return False
        if len(parts) < 2 or parts[1] not in self.c.boundaries:
            self.bad(where, f"{ref}: not a boundary kind docs/contract.md section 2 names ({sorted(self.c.boundaries)})")
        elif parts[1] != "atmosphere" and (len(parts) < 3 or not parts[2]):
            self.bad(where, f"{ref}: a boundary names its site, boundary:{parts[1]}:<site>")
        return True

    def port(self, where: str, region_dir: Path, p: dict) -> dict:
        w = f"{where} port {p.get('id')}"
        for k in ("id", "joins", "quantities", "layers"):
            if k not in p:
                self.bad(w, f"has no {k}")
        joins = p.get("joins", "")
        to_boundary = self.boundary(w, joins)
        kind = joins.split(":")[1] if to_boundary and ":" in joins else None
        role = p.get("role")
        if role is None and kind != "atmosphere":
            self.bad(w, "has no role")
        elif role is not None and role not in self.c.roles:
            self.bad(w, f"role {role!r} is not one of {sorted(self.c.roles)}")
        if kind in BOUNDARY_ROLE and role != BOUNDARY_ROLE[kind]:
            self.bad(w, f"a port at a boundary:{kind} {BOUNDARY_ROLE[kind]}, not {role}")
        if not to_boundary and len(joins.split(":")) != 3:
            self.bad(w, f"joins {joins!r} is neither a boundary nor <block>:<kind>:<id>")
        self.layers(w, p.get("layers") or {})
        qs = p.get("quantities", [])
        for q in qs:
            if not self.c.known_quantity(q):
                self.bad(w, f"quantity {q!r} is in neither contract/quantities.toml nor an extension's registry")
        supplied = p.get("supplied", {})
        for q, by in supplied.items():
            if q not in qs:
                self.bad(w, f"supplied {q} is not among its quantities")
            for b in as_list(by):
                if not self.boundary(w, b):
                    self.source_ok(f"{w} supplied {q}", region_dir, b)
        if "normal" in p and not (isinstance(p["normal"], (int, float)) and 0 <= p["normal"] < 360):
            self.bad(w, f"normal {p['normal']!r} is not degrees from north, 0 to 360")
        out = {k: p[k] for k in ("id", "kind", "joins", "role", "normal", "where", "layers", "quantities", "note") if k in p}
        if supplied:
            out["supplied"] = {q: [self.shown(region_dir, b) for b in as_list(by)] for q, by in supplied.items()}
        return out

    def layers(self, w: str, lay: dict) -> None:
        """A port's vertical structure (docs/contract.md, section 3)."""
        scheme = lay.get("scheme")
        if scheme not in self.c.schemes:
            self.bad(w, f"layers scheme {scheme!r} is not one of {sorted(self.c.schemes)}")
        if scheme == "sigma":
            n, bounds = lay.get("n"), lay.get("bounds")
            if (n is None) == (bounds is None):
                self.bad(w, "a sigma scheme gives either n (even layers) or bounds (its interfaces)")
            elif n is not None and not (isinstance(n, int) and n > 0):
                self.bad(w, f"sigma n {n!r} is not a whole number above 0")
            elif bounds is not None and not (isinstance(bounds, list) and len(bounds) >= 2
                                             and all(isinstance(b, (int, float)) for b in bounds)
                                             and bounds[0] == 0 and bounds[-1] == 1
                                             and all(a < b for a, b in zip(bounds, bounds[1:]))):
                self.bad(w, f"sigma bounds {bounds!r} do not rise from 0 (the surface) to 1 (the bed)")
        if "remap" in lay:
            name = lay["remap"]
            m = self.names.get(name)
            if m is None or m[1] != "layer-remap":
                self.bad(w, f"layers remap {name!r} is not a law of the maths register's layer-remap part")
            else:
                self.used_laws[name] = {"kind": m[0], "what": m[2].what, "source": m[2].source,
                                        "refs": re.findall(r"\bref:([a-z][a-z0-9_]*)", m[2].source)}

    @staticmethod
    def scheme_of(lay: dict) -> tuple:
        """What a port's layers are, for comparing two sides (their remap aside)."""
        return tuple(sorted((k, json.dumps(v)) for k, v in (lay or {}).items() if k != "remap"))

    def join(self, region: str, blocks: dict[str, dict]) -> None:
        """Both sides of every join between two blocks agree."""
        for bid, b in blocks.items():
            for p in b["ports"]:
                parts = p.get("joins", "").split(":")
                if parts[0] == "boundary" or len(parts) != 3:
                    continue
                w = f"{region}/{bid} port {p.get('id')}"
                other_id, kind, pid = parts
                other = blocks.get(other_id)
                q = next((o for o in other["ports"] if o.get("id") == pid and o.get("kind", "port") == kind), None) if other else None
                if q is None:
                    self.bad(w, f"joins {p['joins']}, which is not there")
                    continue
                p["other"] = {"block": other_id, "port": pid}
                back = f"{bid}:{p.get('kind', 'port')}:{p.get('id')}"
                if q.get("joins") != back:
                    self.bad(w, f"{other_id}'s port {pid} joins {q.get('joins')!r}, not back here ({back})")
                if "normal" in p and "normal" in q and abs(((p["normal"] - q["normal"]) % 360) - 180) > 1:
                    self.bad(w, f"normal {p['normal']} is not opposite {other_id}'s {q['normal']}")
                roles = {p.get("role"), q.get("role")}
                if roles not in ({"takes-level", "takes-flow"}, {"shares"}):
                    self.bad(w, f"roles {p.get('role')} and {q.get('role')} are not complementary")
                lp, lq = p.get("layers") or {}, q.get("layers") or {}
                if self.scheme_of(lp) != self.scheme_of(lq):
                    if "remap" not in lp and "remap" not in lq:
                        self.bad(w, f"layer scheme differs from {other_id}'s, and neither side names the remapping law that joins them")
                    for side, lay, blk in ((bid, lp, b), (other_id, lq, other)):
                        if lay.get("scheme") == "single" and not any(r["process"] == "vertical" for r in blk["laws"]):
                            self.bad(w, f"{side}'s single-layer side meets layers, and {side} names no laws.vertical to spread it")
                for q_ in sorted(set(p.get("quantities", [])) - set(q.get("quantities", []))):
                    if q_ not in p.get("supplied", {}):
                        self.bad(w, f"carries {q_}, which {other_id} does not give, and says nothing supplies it")
                a, c = p.get("where"), q.get("where")
                if (isinstance(a, list) and len(a) == 2 and all(isinstance(x, (int, float)) for x in a)
                        and isinstance(c, list) and len(c) == 2 and all(isinstance(x, (int, float)) for x in c)
                        and distance_m(a, c) > WHERE_TOLERANCE_M):
                    self.bad(w, f"where is {distance_m(a, c):.0f} m from {other_id}'s")

    # --- a region ------------------------------------------------------------

    def region(self, region_dir: Path) -> dict | None:
        files = sorted((region_dir / "blocks").glob("*.toml"))
        if not files:
            return None
        rname = region_dir.name
        rt = tomllib.loads((region_dir / "region.toml").read_text(encoding="utf-8"))
        reaches = {r["id"]: r for r in rt.get("reaches", [])}
        blocks: dict[str, dict] = {}
        raw: dict[str, dict] = {}  # each descriptor's block table, for the carved blocks' checks
        for f in files:
            where = f"{rname}/blocks/{f.name}"
            try:
                d = tomllib.loads(f.read_text(encoding="utf-8"))
            except tomllib.TOMLDecodeError as e:
                self.bad(where, f"not TOML: {e}")
                continue
            b = d.get("block", {})
            for k in ("id", "type", "contract", "dims", "laws"):
                if k not in b:
                    self.bad(where, f"has no block.{k}")
            if b.get("id") != f.stem:
                self.bad(where, f"block.id {b.get('id')!r} is not the file's name")
            if b.get("contract") not in self.c.versions:
                self.bad(where, f"contract {b.get('contract')!r} is not a known version ({sorted(self.c.versions)})")
            t = b.get("type")
            if t not in self.c.types:
                self.bad(where, f"type {t!r} is not a block type docs/contract.md section 6 lists")
            elif b.get("dims") not in self.c.types[t]:
                self.bad(where, f"dims {b.get('dims')!r}: a {t} has {sorted(self.c.types[t])}")
            reach = reaches.get(b.get("reach")) if "reach" in b else None
            if "reach" in b and reach is None:
                self.bad(where, f"reach {b['reach']!r} is not in region.toml")
            kind = reach.get("kind") if reach else None
            if kind and KIND_TYPE.get(kind) != t:
                self.bad(where, f"a {kind} reach is a {KIND_TYPE.get(kind)} block, not {t}")
            laws = self.laws(where, b.get("laws", {}), kind, reach.get("maths") if reach else None)
            values = [self.value(where, region_dir, n, v) for n, v in b.get("values", {}).items()]
            for n, v in b.get("values", {}).items() if "carved_from" in b else ():
                if (w := self.carve.value_problem(n, v.get("value") if isinstance(v, dict) else v, t)) is not None:
                    self.bad(where, f"a carved block's value: {w}")
            ports = [self.port(where, region_dir, p) for p in b.get("port", [])]
            ids = [p.get("id") for p in ports]
            for dup in sorted({i for i in ids if ids.count(i) > 1}):
                self.bad(where, f"port id {dup!r} is used twice")
            if any((p.get("layers") or {}).get("scheme") == "single" for p in ports) and "vertical" not in b.get("laws", {}):
                self.bad(where, "a depth-averaged port (single) needs laws.vertical, the profile it assumes")
            blocks[f.stem] = {"id": f.stem, "type": t, "dims": b.get("dims"), "contract": b.get("contract"),
                              **({"reach": b["reach"], "name": reach.get("name", ""), "kind": kind} if reach else {}),
                              **({"note": b["note"]} if "note" in b else {}),
                              "file": self.rel(f), "laws": laws, "values": values, "ports": ports}
            if "carved_from" in b:
                blocks[f.stem]["carved_from"] = b["carved_from"]
                blocks[f.stem]["parts"] = b.get("parts", {})
                raw[f.stem] = b
            elif "reach" in b:
                raw[f.stem] = b
        self.join(rname, blocks)
        self.carved(rname, region_dir, blocks, raw)
        by_reach = {b["reach"]: bid for bid, b in blocks.items() if "reach" in b and "carved_from" not in b}
        for r in reaches:
            if r not in by_reach:
                self.bad(f"{rname}/region.toml", f"reach {r} has no block descriptor")
        for h in rt.get("handoffs", []):
            a, z = by_reach.get(h["from"]), by_reach.get(h["to"])
            if a and z and not any(p.get("joins", "").startswith(f"{z}:") for p in blocks[a]["ports"]):
                self.bad(f"{rname}/region.toml", f"handoff {h['from']} to {h['to']} has no port in {a} joining {z}")
        return {"name": rt.get("name", rname), "blocks": [blocks[k] for k in sorted(blocks)]}

    # --- parts and carving (#178) ---------------------------------------------

    def carved(self, rname: str, region_dir: Path, blocks: dict[str, dict], raw: dict[str, dict]) -> None:
        """Each carved block against its parent, and the region's parts.toml."""
        cv = self.carve
        taken: dict[str, list] = {}
        for bid, b in raw.items():
            if "carved_from" not in b:
                continue
            w = f"{rname}/blocks/{bid}.toml"
            pid = b["carved_from"]
            parent = raw.get(pid)
            if parent is None or "carved_from" in parent:
                self.bad(w, f"carved_from {pid!r} is not a block of the region carved from none")
                continue
            if b.get("type") != parent.get("type") or b.get("reach") != parent.get("reach"):
                self.bad(w, f"a carved block is its parent's type and reach ({parent.get('type')}, {parent.get('reach')})")
            for k, v in b.get("laws", {}).items():
                if parent.get("laws", {}).get(k) != v:
                    self.bad(w, f"laws.{k} {v!r} is not its parent's ({parent.get('laws', {}).get(k)!r}): no solver of ours "
                                "takes a law of its own for part of the water it solves yet")
            for k in parent.get("laws", {}):
                if k not in b.get("laws", {}):
                    self.bad(w, f"names no law for {k}, which its parent runs over it")
            sel = cv.selection(b.get("parts", {}))
            if isinstance(sel, str):
                self.bad(w, f"block.parts: {sel}")
                continue
            topo = cv.topology(region_dir, parent.get("reach", ""))
            for problem in cv.selection_problems(topo, sel, parent.get("type") == "river-reach"):
                self.bad(w, problem)
            for other, osel in taken.get(pid, []):
                if (sel.channels and set(sel.channels) & set(osel.channels)) or (
                        sel.stretch and osel.stretch and sel.stretch[0] < osel.stretch[1] and osel.stretch[0] < sel.stretch[1]):
                    self.bad(w, f"takes part of {pid} that {other} takes too: blocks do not overlap")
            taken.setdefault(pid, []).append((bid, sel))
            mine = {p.get("id") for p in b.get("port", []) if p.get("kind") == "cut"}
            theirs = {p.get("id") for p in parent.get("port", []) if p.get("kind") == "cut" and p.get("joins", "").startswith(f"{bid}:")}
            if {f"{bid}@{c}" for c in mine} != theirs:
                self.bad(w, f"its cuts {sorted(mine)} and {pid}'s ports at them {sorted(theirs)} do not match")
            want = cv.cuts(topo, sel) if topo is not None or sel.stretch else None
            if want is not None and set(want) != mine:
                self.bad(w, f"cut at {sorted(mine)}, but the part meets the rest of {pid} at {sorted(want)}")
            for p in b.get("port", []):
                if p.get("kind") == "cut" and p.get("role") != "shares":
                    self.bad(w, f"cut {p.get('id')} is {p.get('role')}: both sides of a cut solve together (shares)")
        pf = region_dir / cv.PARTS_FILE
        if not pf.exists():
            return
        w = f"{rname}/{cv.PARTS_FILE}"
        try:
            parts = tomllib.loads(pf.read_text(encoding="utf-8")).get("part", [])
        except tomllib.TOMLDecodeError as e:
            self.bad(w, f"not TOML: {e}")
            return
        for i, t in enumerate(parts):
            b = raw.get(t.get("block"))
            if b is None or "carved_from" in b:
                self.bad(w, f"part {i}: block {t.get('block')!r} is not a block of the region (address a carved block's parent)")
                continue
            sel = cv.selection({k: t[k] for k in ("channels", "stretch") if k in t})
            if isinstance(sel, str):
                self.bad(w, f"part {i}: {sel}")
                continue
            for problem in cv.selection_problems(cv.topology(region_dir, b.get("reach", "")), sel, b.get("type") == "river-reach"):
                self.bad(w, f"part {i}: {problem}")
            names = [k for k in t if k not in ("block", "channels", "stretch", "note")]
            if not names:
                self.bad(w, f"part {i} gives no value")
            for k in names:
                v = t[k]
                if (x := self.carve.value_problem(k, v.get("value") if isinstance(v, dict) else v, b.get("type"))) is not None:
                    self.bad(w, f"part {i}: {x}")
                elif not isinstance(v, dict) or "source" not in v:
                    self.bad(w, f"part {i}: {k} has no source")
                else:
                    for src in as_list(v["source"]):
                        self.source_ok(f"{w} part {i} {k}", region_dir, src)

    def run(self) -> dict:
        regions = {}
        for d in sorted(p.parent for p in (self.root / "regions").glob("*/region.toml")):
            r = self.region(d)
            if r:
                regions[d.name] = r
        used = sorted({q for r in regions.values() for b in r["blocks"] for p in b["ports"] for q in p.get("quantities", [])})
        quantities = {}
        for q in used:
            entry = self.c.quantities.get(q) or self.c.quantities.get(self.c.families.get(q.split(":")[0], ""), {})
            quantities[q] = {k: entry[k] for k in ("unit", "kind", "meaning") if k in entry}
        # The whole register, for the model editor (#131): every law a block of each kind
        # may choose for each process, so an alternative is offered only where one exists.
        register = {kind: {part: [{"name": m.name, "what": m.what, "source": m.source,
                                   "refs": re.findall(r"ref:([a-z][a-z0-9_]*)", m.source)} for m in impls]
                           for part, impls in parts.items()}
                    for kind, parts in self.register.items()}
        return {"contract": sorted(self.c.versions)[-1], "regions": regions,
                "laws": {k: self.used_laws[k] for k in sorted(self.used_laws)}, "quantities": quantities,
                "register": register, "profiles": sorted(self.c.profiles)}


def main(argv: list[str]) -> int:
    ch = Checker()
    data = ch.run()
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    if "--check" in argv and (not OUT.exists() or OUT.read_text(encoding="utf-8") != text):
        ch.problems.append("ui/public/blocks.json is out of date: run python tools/check_contract.py --write")
    if "--write" in argv:
        OUT.write_text(text, encoding="utf-8", newline="\n")
    for p in ch.problems:
        print(p)
    blocks = [b for r in data["regions"].values() for b in r["blocks"]]
    ports = sum(len(b["ports"]) for b in blocks)
    print(f"contract: {len(blocks)} blocks, {ports} ports, {len(ch.problems)} problems"
          + (f"; wrote {OUT.relative_to(ROOT).as_posix()}" if "--write" in argv else ""))
    return 1 if ch.problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
