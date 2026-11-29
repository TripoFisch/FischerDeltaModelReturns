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

**A breached levee** is DSM2 input tables added to the Delta's run
(fdmr_plugins.dsm2.breach): the island a basin, its area against level
from the region's islands.toml, joined to its channel by a weir that is
shut until the breach and open after it.
"""

from __future__ import annotations

import json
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


def carried(records: list, gauges: list, changes: list[Release], t0: int, step: int, length: float,
            wave_scale=None, water_factor=None) -> tuple[list, list[Added]]:
    """The reach's gauge records with its release changed and the change
    carried down to each gauge below at the wave's speed; and the change at
    each gauge, release first. `records` and `gauges` are in the same order
    (fdmr_runner.publish.river_chain's), the release gauge among them."""
    from fdmr_plugins.river_routing import model

    k = next(i for i, g in enumerate(gauges) if g.role == "release")
    base = model.filled(records[k].flow)
    new = model.filled(released(base, t0, step, changes))
    d = [a - b for a, b in zip(new, base)]
    lag = model.travel_times(length, records, wave_scale=wave_scale, water_factor=water_factor)
    out, added = [], []
    for g, r, t in zip(gauges, records, lag):
        if r.chainage < records[k].chainage:
            out.append(r)
            continue
        shift = (t - lag[k]) / step
        add = [model.at(d, i - shift) for i in range(len(d))]
        flow = [None if v is None else max(v + a, 0.0) for v, a in zip(r.flow, add)]
        out.append(model.GaugeRecord(r.chainage, r.shape, flow))
        added.append(Added(g.source, g.site, t0, step, add, g.parameter))
    return out, added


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
