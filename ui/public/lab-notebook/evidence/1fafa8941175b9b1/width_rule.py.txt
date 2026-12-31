"""Map a forecast element to an earlier channel survey and fixed responses."""

import csv
import hashlib
import math
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from statistics import median

from tidal_shape import TRIALS

SHAPE_SHA = "1ab1c4aafb1bed62c7605acefdb2aed10469a17d71d4c5539471504166f1a9fa"
CFG_SHA = "93f18a0a1327ea4378fd92f538e9a6bb9d22151770b29d91e80d43ac876caf3a"
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
MODES = ("issued", "delay", "advance", "paths", "storage", "aspect", "width", "rank")


@dataclass(frozen=True)
class Shape:
    channel: int
    width: float
    aspect: float
    rank: float
    aspect_arm: str
    width_arm: str


def read_files(root):
    """Read only the six earlier channel sections and configured station IDs."""
    path = root / "bay_reaches_20261229" / "analogue-shape.csv"
    config = root.parents[1] / "regions" / "sf-bay-delta" / "dsm2.toml"
    for p, seal in [(path, SHAPE_SHA), (config, CFG_SHA)]:
        if hashlib.sha256(p.read_bytes()).hexdigest() != seal:
            raise ValueError("wrong channel inventory")
    with path.open(encoding="utf8") as f:
        shapes = inventory(csv.DictReader(f))
    cfg = tomllib.loads(config.read_text(encoding="utf8"))["assimilation"]
    registered = defaultdict(set)
    for record in cfg["stations"] + cfg["held_out"]:
        if "channel" in record:
            registered[record["source"], record["site"]].add(record["channel"])
    return shapes, registered


def inventory(records):
    blocks = defaultdict(list)
    for r in records:
        blocks[r["case"]].append(
            (
                int(r["channel"]),
                float(r["width"]),
                float(r["depth"]),
                int(r["nsec"]),
                float(r["covered"]),
            )
        )
    if set(blocks) != set(CASES):
        raise ValueError("missing geometry clock")
    orders = {tuple(row[0] for row in block) for block in blocks.values()}
    if len(orders) != 1:
        raise ValueError("element order changed")
    channels = orders.pop()
    if len(channels) != len(set(channels)):
        raise ValueError("ambiguous channel IDs")
    raw = {}
    for k, uid in enumerate(channels):
        rows = [blocks[c][k] for c in CASES]
        if all(
            w > 0 and h > 0 and math.isfinite(w + h) and n >= 2 and full == 1
            for _, w, h, n, full in rows
        ):
            raw[k] = (
                uid,
                median(r[1] for r in rows),
                median(r[1] / r[2] for r in rows),
            )
    if not raw:
        raise ValueError("no qualified sections")
    width = median(row[1] for row in raw.values())
    ratios = [row[2] for row in raw.values()]
    aspect = median(ratios)

    def split(x, limit):
        return "paths" if x >= limit else "delay"

    def rank(x):
        return sum((v < x) + 0.5 * (v == x) for v in ratios) / len(ratios)

    return {
        k: Shape(uid, w, a, rank(a), split(a, aspect), split(w, width))
        for k, (uid, w, a) in raw.items()
    }


def identify(indices, shapes, registered, source, site):
    if len(indices) != 1:
        return "ambiguous", None
    g = shapes.get(next(iter(indices)))
    if g is None:
        return "no section", None
    ids = registered.get((source, site), set())
    if ids and ids != {g.channel}:
        return "configuration mismatch", None
    return "confirmed" if ids else "element only", g


def choose(operators, shape):
    """Uniform controls run on supported clocks irrespective of map support."""
    values = dict(zip(("issued", *TRIALS), operators, strict=True))
    for name in ("width", "aspect", "rank"):
        values[name] = values["issued"]
    if shape:
        values["width"] = values[shape.width_arm]
        values["aspect"] = values[shape.aspect_arm]
        values["rank"] = (1 - shape.rank) * values["delay"] + shape.rank * values[
            "storage"
        ]
    return tuple(values[n] for n in MODES)
