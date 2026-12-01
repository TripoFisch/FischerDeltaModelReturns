"""A what-if's changes to the water (#130): a dam's release set to another
flow, and an island's levee breached. The runner's what-if jobs
(fdmr_runner.whatif) build them from the owner's specification; the cycle's
own steps then run with them (fdmr_runner.publish for the rivers,
fdmr_runner.delta for the Delta), so a what-if is the live forecast with
only its changes made.

**A changed release.** A river-routing reach's release gauge (its dam's
release, the reach's top) is set to the given flow from `start` to `end`
(none: to the end of the forecast), in place of what it measured or was
forecast to release. The difference, changed less as it was, is carried
down the reach as the model carries any change at its release: unchanged
in size, at the wave's speed (fdmr_plugins.river_routing.model.build,
`travel_times`), to every main gauge below, whose records then hold it.
Water taken or added on the way by anyone reacting to the change (a
diversion, a reservoir below) is not modelled. Where the reach's last gauge
is one of the Delta's live inputs (where the river enters the Delta), the Delta's
run takes the same difference there (`Added`), so the change carries on
into the Delta. Where the Delta reads a gauge higher up the reach (its
release, for a reach with one gauge), it takes that gauge's change.

**Through a join (#159).** A reach that joins another river (a tributary
the main stem, or one tributary another) carries the change on past its last
gauge to its mouth, at the wave's speed there, and hands it to the river it
joins (`Joined`): that river's gauges below the join take it, lagged by
its own wave's travel from the join, and so on down to the Delta's input.
The upstream reach is run first (fdmr_runner.publish runs reaches
upstream-first), so its change is ready when the river below is run.

**A breached levee** is DSM2 input tables added to the Delta's run
(fdmr_plugins.dsm2.breach): the island a basin, its area against level
from the region's islands.toml, joined to its channel by a weir that is
shut until the breach and open after it.
"""

from __future__ import annotations

import json
import math
import tomllib
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

DAY = 86_400


def stamp(t: str) -> int:
    """Seconds since 1970 UTC of an ISO time such as 2026-11-29T19:00Z."""
    return int(datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp())


def utc(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


@dataclass(frozen=True)
class Release:
    """A release gauge's flow set to `flow_m3s` from `start` to `end` (UTC s; end None: to the end)."""

    reach: str
    flow_m3s: float
    start: int
    end: int | None = None

    def covers(self, t: int) -> bool:
        return t >= self.start and (self.end is None or t < self.end)


def released(flow: list[float | None], t0: int, step: int, changes: list[Release]) -> list[float | None]:
    """A release gauge's series on its grid with the changes made (the last change to cover a time stands)."""
    out = list(flow)
    for i in range(len(out)):
        for c in changes:
            if c.covers(t0 + i * step):
                out[i] = c.flow_m3s
    return out


@dataclass
class Added:
    """A change in flow at a gauge (its source, site and parameter, as the
    store keeps its flow), m3/s on a grid from `t0` every `step` seconds:
    none before the grid, its last value held after it."""

    source: str
    site: str
    t0: int
    step: int
    add: list[float]
    parameter: str = "discharge"

    def at(self, t: float) -> float:
        x = (t - self.t0) / self.step
        if x < 0 or not self.add:
            return 0.0
        if x >= len(self.add) - 1:
            return self.add[-1]
        i = int(x)
        f = x - i
        return self.add[i] * (1 - f) + self.add[i + 1] * f

    def on(self, t0: int, step: int, n: int) -> list[float]:
        return [self.at(t0 + i * step) for i in range(n)]


@dataclass
class Joined:
    """A change in flow arriving at a river from a reach that joins it
    (#159): at `at_m` along the river, m3/s on the grid from `t0` every
    `step` s, from the reach `source`."""

    to: str
    at_m: float
    t0: int
    step: int
    add: list[float]
    source: str = ""


def carried(records: list, gauges: list, changes: list[Release], t0: int, step: int, length: float,
            wave_scale=None, water_factor=None) -> tuple[list, list[Added]]:
    """The reach's gauge records with its release changed and the change
    carried down to each gauge below at the wave's speed; and the change at
    each gauge, release first. `records` and `gauges` are in the same order
    (fdmr_runner.publish.river_chain's), the release gauge among them."""
    out, added, _ = carried_on(records, gauges, changes, t0, step, length, wave_scale, water_factor)
    return out, added


def carried_on(records: list, gauges: list, changes: list[Release], t0: int, step: int, length: float,
               wave_scale=None, water_factor=None, incoming: list[Joined] = ()) -> tuple[list, list[Added], list[float]]:
    """`carried`, with changes arriving from reaches that join this one
    (`incoming`, each taken at every gauge below its join, lagged by the
    wave's travel from there), and the whole change at the reach's end
    (its mouth), for the river it joins. A gauge's change is its release's
    and the incoming ones' together."""
    from fdmr_plugins.river_routing import model

    n = len(records[0].flow)
    # The wave's travel time to each gauge, and to the reach's end: a gauge there, flowing as the last.
    gs = sorted(range(len(records)), key=lambda i: records[i].chainage)
    last = records[gs[-1]]
    ends = list(records)
    if length > last.chainage + 1.0:
        ends.append(model.GaugeRecord(length, last.shape, last.flow))
    more = len(ends) - len(records)
    ws = list(wave_scale) + [wave_scale[-1]] * more if wave_scale else None
    wf = list(water_factor) + [water_factor[-1]] * more if water_factor else None
    lag = model.travel_times(length, ends, wave_scale=ws, water_factor=wf)
    lag_end = lag[-1] if more else lag[gs[-1]]
    xs = sorted((r.chainage, t) for r, t in zip(ends, lag))

    def lag_at(x: float) -> float:  # the travel time at a place along the reach, linear between gauges
        if x <= xs[0][0]:
            return xs[0][1]
        for (x0, a), (x1, b) in zip(xs, xs[1:]):
            if x <= x1:
                return a + (b - a) * (x - x0) / (x1 - x0) if x1 > x0 else b
        return xs[-1][1]

    parts: list[tuple[float, float, list[float]]] = []  # (from chainage, its travel time, change there)
    if changes:
        k = next(i for i, g in enumerate(gauges) if g.role == "release")
        base = model.filled(records[k].flow)
        new = model.filled(released(base, t0, step, changes))
        parts.append((records[k].chainage, lag[k], [a - b for a, b in zip(new, base)]))
    for j in incoming:
        d = [j.add[i] if i < len(j.add) else j.add[-1] for i in range(n)] if j.t0 == t0 and j.step == step else             [Added("", "", j.t0, j.step, j.add).at(t0 + i * step) for i in range(n)]
        parts.append((j.at_m, lag_at(j.at_m), d))

    def change_at(x: float, t: float) -> list[float]:
        out = [0.0] * n
        for x0, t_from, d in parts:
            if x >= x0 - 1e-6:
                shift = (t - t_from) / step
                for i in range(n):
                    out[i] += model.at(d, i - shift)
        return out

    out, added = [], []
    reached = [False] * len(records)
    for i, (g, r, t) in enumerate(zip(gauges, records, lag)):
        if not any(r.chainage >= x0 - 1e-6 for x0, _, _ in parts):
            out.append(r)
            continue
        reached[i] = True
        add = change_at(r.chainage, t)
        flow = [None if v is None else max(v + a, 0.0) for v, a in zip(r.flow, add)]
        out.append(model.GaugeRecord(r.chainage, r.shape, flow))
        added.append(Added(g.source, g.site, t0, step, add, g.parameter))
    mouth = change_at(length, lag_end) if parts else [0.0] * n
    return out, added, mouth


def islands(region_dir: Path) -> dict:
    """The region's islands a what-if may breach (regions/<id>/islands.toml), by id; none: {}."""
    p = Path(region_dir) / "islands.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")).get("island", {}) if p.exists() else {}


def write(path: Path, scenario: dict) -> None:
    """The scenario file the cycle's steps read (`--what-if`)."""
    def plain(x):
        return asdict(x) if hasattr(x, "__dataclass_fields__") else x

    path.write_text(json.dumps({k: [plain(x) for x in v] if isinstance(v, list) else v for k, v in scenario.items()},
                               separators=(",", ":")), encoding="utf-8")


def read(path: Path | str | None) -> dict:
    """A scenario file: `releases` as Release, `added` as Added, `breaches` as dicts, the rest as given."""
    if not path:
        return {}
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return {**raw, "releases": [Release(**r) for r in raw.get("releases", [])],
            "added": [Added(**a) for a in raw.get("added", [])], "breaches": raw.get("breaches", [])}


# --- A river's levee breached (#159; specification 7.6) ---------------------------------------------
#
# A breach in a river's levee takes flow out onto the floodplain behind it. The routing model is not a flood
# model, so this is a rough guide: the breach is a sink at its place on the reach, its flow by the same weir
# law as a breach in the Delta (DSM2's calcWeirFlow, as fdmr_math's gates take it: q = C sqrt(2 g) A sqrt(h),
# A the width times the depth over the crest on the high side, h the head, drowned or free), between the
# river's level there and the floodplain's, a pool filling by its area against level. The river's level is
# its gauge's (datum and gauge height, measured; after the last reading, held and moved by the channel's
# depth for the flow), with the site's own offset from the gauge. Whatever the breach takes is carried down
# the river as a smaller flow (`carried_on`), on past any join and into the Delta, as a changed release is.

G = 9.80665  # m/s2
SUB_S = 60  # s: the pool's step inside each 15-minute step


@dataclass(frozen=True)
class RiverBreach:
    """A river's levee breached: its reach and place on it (m along it), the
    breach's crest (m, the region's datum), width (m) and weir coefficient,
    the floodplain's area against level (m, m², rising; the first level its
    floor), when it opens (UTC s) and over how many minutes, and the gauge
    whose level gives the river's there, with the water surface's offset
    from that gauge to the site (m, negative downstream)."""

    name: str
    reach: str
    at_m: float
    crest_m: float
    width_m: float
    coef: float
    levels: tuple[float, ...]
    areas: tuple[float, ...]
    at: int
    level_gauge: str
    level_offset_m: float = 0.0
    open_min: int = 60


def pool_volume(z: float, levels, areas) -> float:
    """m3 below a level, from an area against level (the first area a flat floor, then linear; walls above)."""
    if z <= levels[0]:
        return 0.0
    v, z0, a0 = 0.0, levels[0], areas[0]
    for z1, a1 in zip(levels[1:], areas[1:]):
        if z <= z1:
            a = a0 + (a1 - a0) * (z - z0) / (z1 - z0)
            return v + (a0 + a) / 2 * (z - z0)
        v += (a0 + a1) / 2 * (z1 - z0)
        z0, a0 = z1, a1
    return v + a0 * (z - z0)


def pool_level(v: float, levels, areas) -> float:
    """The level holding a volume (the inverse of `pool_volume`)."""
    if v <= 0:
        return levels[0]
    lo, hi = levels[0], levels[-1] + 1.0
    while pool_volume(hi, levels, areas) < v:
        hi += max(1.0, hi - lo)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pool_volume(mid, levels, areas) < v else (lo, mid)
    return (lo + hi) / 2


def weir_flow(z_from: float, z_to: float, crest: float, width: float, coef: float) -> float:
    """A weir's flow, m3/s, from -> to (negative the other way), by DSM2's law (fdmr_math gate.rs)."""
    hi, lo = max(z_from, z_to), min(z_from, z_to)
    if hi <= crest or width <= 0:
        return 0.0
    area = width * (hi - crest)
    head = hi - lo if lo > crest else hi - crest
    q = coef * math.sqrt(2 * G) * area * math.sqrt(max(head, 0.0))
    return q if z_from >= z_to else -q


def river_sink(b: RiverBreach, level: list[float], flow: list[float], t0: int, step: int) -> tuple[list[float], list[float]]:
    """The breach's take from the river, m3/s on the grid (negative: out of
    the river), and the floodplain's level, m. It takes no more than the
    river carries there; water comes back when the floodplain stands higher."""
    v, z = 0.0, b.levels[0]
    sink, pool = [], []
    for i, (zr, q_river) in enumerate(zip(level, flow)):
        took = 0.0
        for k in range(step // SUB_S):
            t = t0 + i * step - step + (k + 1) * SUB_S
            f = 0.0 if t < b.at else min(1.0, (t - b.at) / (60 * b.open_min)) if b.open_min else 1.0
            q = f * weir_flow(zr, z, b.crest_m, b.width_m, b.coef)
            q = min(q, max(q_river, 0.0))
            q = max(q, -v / SUB_S)  # no more back than the floodplain holds
            v = max(v + q * SUB_S, 0.0)
            z = pool_level(v, b.levels, b.areas)
            took += q
        sink.append(-took / (step // SUB_S))
        pool.append(z)
    return sink, pool


def flow_at(records: list, at_m: float) -> list[float]:
    """The flow at a place along a reach, linear in chainage between the gauges either side (held past the ends)."""
    from fdmr_plugins.river_routing import model

    rs = sorted(records, key=lambda r: r.chainage)
    up = [r for r in rs if r.chainage <= at_m]
    down = [r for r in rs if r.chainage > at_m]
    a = up[-1] if up else rs[0]
    b = down[0] if down else rs[-1]
    fa, fb = model.filled(a.flow), model.filled(b.flow)
    w = 0.0 if b.chainage <= a.chainage else (at_m - a.chainage) / (b.chainage - a.chainage)
    return [x * (1 - w) + y * w for x, y in zip(fa, fb)]


def depth(shape, q: float) -> float:
    """The channel's mean depth (area over width), m, at a flow."""
    q = max(q, 0.1)
    return shape.area(q) / max(shape.width(q), 1e-6)


def site_level(measured: list[float | None], i_now: int, shape, q_base: list[float], q_new: list[float], offset: float) -> list[float]:
    """The river's level at a breach: the gauge's measured level to now (its
    last reading held after), with the site's offset, moved by the channel's
    depth for the what-if's flow against the base flow, and after now by the
    base flow's own change from now."""
    from fdmr_plugins.river_routing import model

    z = model.filled(measured[: i_now + 1])
    z_now = z[-1]
    out = []
    for i in range(len(q_new)):
        base = z[i] if i <= i_now else z_now + depth(shape, q_base[i]) - depth(shape, q_base[i_now])
        out.append(base + offset + depth(shape, q_new[i]) - depth(shape, q_base[i]))
    return out


def river_breaches(region_dir: Path) -> dict:
    """The region's river levees a what-if may breach (regions/<id>/river_breaches.toml), by id; none: {}."""
    p = Path(region_dir) / "river_breaches.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")).get("site", {}) if p.exists() else {}
