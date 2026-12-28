"""What runs each reach in a cycle: the reach drivers (#180).

A region's cycle (fdmr_runner.cycle) is built from its reaches, not from the
names of its files. Each reach in region.toml has a `kind` and, when another
model makes its flows, a `flow_source` (or, for a network built from open
data, a `network`). A driver is the code that runs one kind of reach from one
kind of source: what it needs beside region.toml, in which kinds of cycle it
runs, the command that runs it, and what it publishes. The cycle finds each
reach's driver here, orders the reaches by the region's `[[handoffs]]` (the
water's way, so a reach runs after the reach it takes its water from), and
publishes them together.

So a new region whose reaches are of kinds and sources already driven needs
data files only. A new kind of reach, or a new external model, is one entry
in DRIVERS and the module it runs; nothing in runner/schedule changes.

This is the one runner module that names the external models' sources (as
fdmr_runner.fetch is for data sources): seams.toml [model_names].

A river-routing reach has no driver of its own: fdmr_runner.publish routes
the rivers itself, every cycle (INLINE_KINDS).
"""

from __future__ import annotations

import heapq
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import tomllib

# Kinds of reach fdmr_runner.publish runs itself, in every cycle.
INLINE_KINDS = ("river-routing",)

# The kinds of cycle (runner/schedule/cycle.sh, fdmr_runner.schedule): `hourly`,
# gauges, forecasts and every reach run from them; `full`, the same plus every
# reach an external model's forecast drives (its runs are long, so every 6
# hours where scheduled); `nightly`, the hourly's work plus measurements,
# recalibration and the nightly regime. `delta` was `full`'s name before
# 1 Dec 2026 and is still read as it.
MODES = ("hourly", "full", "nightly")
ALIASES = {"delta": "full"}


def mode_of(name: str) -> str:
    """A cycle kind's name, its old name read as the new."""
    m = ALIASES.get(name, name)
    if m not in MODES:
        raise ValueError(f"unknown kind of cycle {name!r}; the kinds are {list(MODES)}")
    return m


@dataclass
class Ctx:
    """One region's cycle, as its steps need it."""
    region: str          # the region's id (its folder's name)
    rdir: Path           # regions/<id>
    data: Path           # the runner's data root (FDMR_DATA)
    store: Path          # the store's file
    py: str              # the runner's Python
    asked: int           # when the cycle asked for its lock (s since 1970): deadlines count from it
    cmems: str = ""      # Copernicus Marine's toolbox program
    reaches: list[dict] = field(default_factory=list)
    handoffs: list[dict] = field(default_factory=list)

    def m(self, module: str, *args) -> list[str]:
        return [self.py, "-m", module, *map(str, args)]


@dataclass(frozen=True)
class Step:
    """One step a driver adds to a cycle: run `command` (None, with a reason
    in `skip`, when it cannot run now) and record it as `name`."""
    name: str
    label: str
    command: list[str] | None
    skip: str = ""
    dirs: tuple[Path, ...] = ()
    must_work: bool = True   # False: a failure is recorded but does not fail the cycle
    recorded: bool = True    # False: not one of the steps before publish (not in cycle-steps)


@dataclass(frozen=True)
class Driver:
    name: str
    kind: str
    matches: Callable[[dict], bool]
    label: str                         # how the cycle's log names its step
    config: str | None                 # the file beside region.toml it needs, if any
    modes: tuple[str, ...]             # the kinds of cycle it runs in
    cost: int                          # among reaches the handoffs leave unordered, the cheaper runs first
    run: Callable[[Ctx, dict, int], Step]
    step_name: str | None = None       # the step's name in cycle-steps (default: the reach's id)
    folder_name: str | None = None     # its folder under the data root (default: the reach's id)
    one_per_region: bool = False       # one step for every reach it drives (the open network's)
    publish_when_held: bool = False    # linked into the publish only once it has published once
    before: tuple[Callable[[Ctx, dict, int], Step | None], ...] = ()  # prerequisites before this reach
    after: tuple[Callable[[Ctx, dict, str, int], Step | None], ...] = ()  # steps after every reach's, before publish
    late: tuple[Callable[[Ctx, dict, str, int], Step | None], ...] = ()   # steps after publish and the nightly regime

    def folder(self, ctx: Ctx, reach: dict) -> Path:
        return ctx.data / (self.folder_name or reach["id"]) / ctx.region

    def published(self, ctx: Ctx, reach: dict) -> Path:
        return self.folder(ctx, reach) / "published" / "latest"


def _neighbours(ctx: Ctx, reach: dict, this_end: str, other_end: str) -> list[tuple[Driver, dict]]:
    """The driven reaches at the other end of `reach`'s [[handoffs]]."""
    by_id = {r["id"]: r for r in ctx.reaches}
    out = []
    for h in ctx.handoffs:
        r = by_id.get(h.get(other_end)) if h.get(this_end) == reach["id"] else None
        d = driver_of(r) if r else None
        if d:
            out.append((d, r))
    return out


def _upstream(ctx: Ctx, reach: dict) -> list[tuple[Driver, dict]]:
    """The driven reaches that hand their water to `reach`."""
    return _neighbours(ctx, reach, "to", "from")


def _downstream(ctx: Ctx, reach: dict) -> list[tuple[Driver, dict]]:
    """The driven reaches `reach` hands its water to."""
    return _neighbours(ctx, reach, "from", "to")


def _left(ctx: Ctx, now: int, minutes: int) -> int:
    """Seconds left until `minutes` into the cycle."""
    return ctx.asked + minutes * 60 - now


# --- the drivers ---------------------------------------------------------------

def _open_network(ctx: Ctx, reach: dict, now: int) -> Step:
    # Our own solver on a network built from open data (#152), from the
    # store's readings, every cycle. About 4 s and well under 1 GB for the
    # Rhine-Meuse's (29 Nov 2026); 10 minutes keeps a hang from holding the cycle.
    d = DRIVER["open-network"]
    pub = d.folder(ctx, reach) / "published"
    return Step("network", d.label, ["timeout", "600", *ctx.m("fdmr_runner.network_run", ctx.rdir, ctx.store, pub)], dirs=(pub,))


def _external_network(ctx: Ctx, reach: dict, now: int) -> Step:
    d = DRIVER["dsm2"]
    f = d.folder(ctx, reach)
    return Step("dsm2", d.label, ctx.m("fdmr_runner.delta", ctx.rdir, ctx.store, f / "runs", "--publish", f / "published"),
                dirs=(f / "runs", f / "published"))


def _canals(ctx: Ctx, reach: dict, now: int) -> Step:
    d = DRIVER["canals"]
    f = d.folder(ctx, reach)
    up = [u.published(ctx, r) for u, r in _upstream(ctx, reach)]
    if not up or not up[0].exists():
        return Step(reach["id"], d.label, None, skip="the network it draws from has not published")
    return Step(reach["id"], d.label, ctx.m("fdmr_runner.canals", "publish", ctx.rdir, up[0], f / "published"),
                dirs=(f / "published",))


def _coast_partner(ctx: Ctx, reach: dict) -> tuple[Driver, dict] | None:
    partners = [(d, r) for d, r in _downstream(ctx, reach)
                if d.name == "ofs-coast" and (ctx.rdir / d.config).exists()]
    if len(partners) > 1:
        raise ValueError("a field's ownership cut supports only one coastal receiving grid")
    return partners[0] if partners else None


def _coast_grid(ctx: Ctx, reach: dict, now: int) -> Step | None:
    partner = _coast_partner(ctx, reach)
    if partner is None:
        return None
    d, r = partner
    # Usually a local read. Bootstrap must finish before Bay cuts ownership;
    # a missing or mismatched grid is independently rejected by Bay as well.
    return Step(r["id"] + "-grid", "coastal grid preflight",
                ["timeout", "300", *ctx.m("fdmr_runner.coast", ctx.rdir, d.folder(ctx, r),
                                          "--grid-only", "--stop-by", now + 240)])


def _ofs_field(ctx: Ctx, reach: dict, now: int) -> Step:
    d = DRIVER["ofs-field"]
    f = d.folder(ctx, reach)
    cmd = ctx.m("fdmr_runner.bay", ctx.rdir, f, "--publish", f / "published", "--archive", "--store", ctx.store)
    for u, r in _upstream(ctx, reach)[:1]:  # the network that hands it its outflow forecast
        cmd += ["--delta", str(u.published(ctx, r))]
    partner = _coast_partner(ctx, reach)
    if partner is not None:
        c, r = partner
        cmd += ["--coast-grid", str(c.folder(ctx, r) / "grid.npz")]
    return Step(reach["id"], d.label, cmd, dirs=(f / "published",))


def _ofs_coast(ctx: Ctx, reach: dict, now: int) -> Step:
    # The coast past a field (#113): NOAA's coastal model, joined to the
    # field just published. NOAA's servers never hold the cycle past its 50
    # minutes: it fetches for at most [budget] fetch_min minutes (its toml)
    # and starts no fetch after 28 minutes of the unit's 50, which leaves the
    # shadow its 15, the publish its 2 and its own work after fetching (about
    # 3); it is stopped at 35 minutes whatever it waits on, or not started
    # with less than 5 left. The archive its extension is fitted to grows by
    # at most 64 output times a run (about 2 minutes).
    d = DRIVER["ofs-coast"]
    f = d.folder(ctx, reach)
    left = _left(ctx, now, 35)
    if left <= 300:
        return Step(reach["id"], d.label, None, skip=f"{left} s left of the cycle's first 35 minutes")
    cmd = ["timeout", str(left), *ctx.m("fdmr_runner.coast", ctx.rdir, f, "--publish", f / "published", "--archive",
                                        "--archive-limit", 64, "--store", ctx.store)]
    for u, r in _upstream(ctx, reach)[:1]:
        cmd += ["--bay", str(u.published(ctx, r))]
    cmd += ["--stop-by", str(ctx.asked + 28 * 60)]
    return Step(reach["id"], d.label, cmd, dirs=(f / "published",))


def _cmems_sea(ctx: Ctx, reach: dict, now: int) -> Step:
    # Check the age of the last complete fetch on the regional cycle. The
    # model renews its 7-day forecast once a day. The toolbox runs as its own
    # program from a venv of its own, with the account's credentials it keeps
    # itself; without it the step is left out. Its fetching stops starting
    # calls after [budget] fetch_min minutes (its toml) or 30 minutes into the
    # cycle; 35 minutes stops it whatever.
    d = DRIVER["cmems-sea"]
    f = d.folder(ctx, reach)
    receipt = d.published(ctx, reach) / "reach.json"
    if receipt.is_file():
        cfg = tomllib.loads((ctx.rdir / "sea.toml").read_text(encoding="utf-8"))
        try:
            entry = json.loads(receipt.read_bytes())
            checked = datetime.fromisoformat(entry["now"].replace("Z", "+00:00"))
            age = now - checked.timestamp()
            if (checked.tzinfo and entry.get("sea_checked") == int(checked.timestamp())
                    and 0 <= age < float(cfg.get("refresh_h", 20)) * 3600):
                return Step(reach["id"], d.label, None, skip="all sea fields recently checked")
        except (KeyError, ValueError, TypeError, AttributeError, OSError):
            pass  # A missing or malformed receipt cannot defer the next check.
    if not ctx.cmems or not Path(ctx.cmems).exists():
        return Step(reach["id"], d.label, None, skip=f"no Copernicus Marine toolbox at {ctx.cmems}")
    left = _left(ctx, now, 35)
    if left <= 300:
        return Step(reach["id"], d.label, None, skip=f"{left} s left of the cycle's first 35 minutes")
    return Step(reach["id"], d.label, ["timeout", str(left), *ctx.m("fdmr_runner.sea", ctx.rdir, f, "--publish", f / "published",
                                                                     "--cmems", ctx.cmems, "--stop-by", ctx.asked + 30 * 60)],
                dirs=(f / "published",))


def _exchange(ctx: Ctx, reach: dict, mode: str, now: int) -> Step | None:
    # What a field draws in from the sea and what leaves for good (#110):
    # parcel runs on its published fields, nightly; its next publish carries
    # the result. The runs forward in time take the fields of the reaches it
    # hands water to too (#161). About 5 minutes and 0.3 GB (docs/run-times.md).
    d = DRIVER["ofs-field"]
    if mode != "nightly" or not (ctx.rdir / "exchange.toml").exists() or not d.published(ctx, reach).exists():
        return None
    cmd = ctx.m("fdmr_runner.exchange", ctx.rdir, d.folder(ctx, reach), "--store", ctx.store)
    for dn, r in _downstream(ctx, reach):
        cmd += ["--with-reach", f"{r['id']}={dn.folder(ctx, r)}"]
    return Step("exchange", "exchange at the mouth (parcels)", cmd)


def _timescales(ctx: Ctx, reach: dict, mode: str, now: int) -> Step | None:
    # A network's residence time, exposure time and return coefficient by
    # spring and neap tide (#197): parcel runs on its published flows,
    # nightly; its next publish carries them (timescales.json in its work
    # dir). For the reach network_timescales.toml names (without one, the
    # region's first network reach). The Delta's took 17 s and 0.16 GB on 1
    # Dec 2026's published days (docs/run-times.md); 10 minutes keeps a hang
    # from holding the cycle.
    cfg = ctx.rdir / "network_timescales.toml"
    if mode != "nightly" or not cfg.exists():
        return None
    want = tomllib.loads(cfg.read_text(encoding="utf-8")).get("reach")
    if want is None:
        want = next((r["id"] for r in ctx.reaches if r.get("kind") == "1d-tidal-network"), None)
    d = driver_of(reach)
    if reach["id"] != want or not d.published(ctx, reach).exists():
        return None
    return Step("timescales", "the network's time scales (parcels)",
                ["timeout", "600", *ctx.m("fdmr_runner.network_timescales", ctx.rdir, d.folder(ctx, reach))])


def _shadow(ctx: Ctx, reach: dict, mode: str, now: int) -> Step | None:
    # Our own solver beside the external model over the run's last days
    # (fdmr_runner.shadow, #120): after everything the published run needs,
    # and never failing the cycle. It took 73 s on CT 705 (29 Nov 2026); 15
    # minutes keeps a hang from holding the cycle past its unit's timeout.
    d = driver_of(reach)
    if mode != "full" or not d.published(ctx, reach).exists():
        return None
    f = d.folder(ctx, reach)
    return Step("shadow", f"shadow (our solver beside {d.name})",
                ["timeout", "900", *ctx.m(SHADOWS[d.name], ctx.rdir, f / "runs", d.published(ctx, reach),
                                            "--versions", f / "versions", "--store", ctx.store)],
                must_work=False)


def _coast_levels(ctx: Ctx, reach: dict, mode: str, now: int) -> Step | None:
    # The coastal model's own 3D fields (#149), in a run of their own after
    # everything published: the newest first, for at most [model_levels]
    # budget_min minutes a night, none started after 44 minutes of the
    # unit's 50, stopped after 10 minutes or at 47 whatever it waits on. A
    # slow server delays them, never the cycle, and does not fail it.
    if mode != "nightly":
        return None
    d = DRIVER["ofs-coast"]
    left = min(_left(ctx, now, 47), 600)
    if left <= 60:
        return Step("levels", "the coast's model levels", None, skip=f"{left} s left of the cycle's first 47 minutes",
                    must_work=False, recorded=False)
    return Step("levels", "the coast's model levels",
                ["timeout", str(left), *ctx.m("fdmr_runner.coast", ctx.rdir, d.folder(ctx, reach), "--levels",
                                              "--stop-by", ctx.asked + 44 * 60)],
                must_work=False, recorded=False)


def _source(prefix: str) -> Callable[[dict], bool]:
    return lambda r: str(r.get("flow_source", "")).startswith(prefix)


DRIVERS: tuple[Driver, ...] = (
    Driver("open-network", "1d-tidal-network", lambda r: bool(r.get("network")), "network (our solver)", None,
           MODES, 1, _open_network, step_name="network", folder_name="network", one_per_region=True,
           after=(_timescales,)),
    Driver("canals", "canal-network", lambda r: True, "canals", "canals.toml", ("full",), 2, _canals),
    Driver("cmems-sea", "coastal-field", _source("cmems:"), "sea (Copernicus Marine)", "sea.toml", MODES, 3,
           _cmems_sea, publish_when_held=True),
    Driver("ofs-field", "2d-field", _source("noaa-ofs:"), "field (NOAA)", "bay.toml", ("full",), 4, _ofs_field,
           before=(_coast_grid,), after=(_exchange,)),
    Driver("ofs-coast", "coastal-field", _source("noaa-ofs:"), "coast (NOAA)", "coast.toml", ("full",), 4, _ofs_coast,
           late=(_coast_levels,)),
    Driver("dsm2", "1d-tidal-network", lambda r: r.get("flow_source") == "dsm2", "DSM2", "dsm2.toml", ("full",), 5,
           _external_network, step_name="dsm2", after=(_timescales, _shadow)),
)
DRIVER = {d.name: d for d in DRIVERS}
# The order of the steps after every reach's, whichever reach each belongs
# to: what the water's order puts first (the Delta before the Bay) need not
# run first. A field's exchange at the mouth, a network's time scales, then
# the shadows, which never fail the cycle.
AFTER = (_exchange, _timescales, _shadow)
# Our own solver beside an external model (#120): by driver. A driver not
# listed has no shadow yet.
SHADOWS = {"dsm2": "fdmr_runner.shadow"}


def driver_of(reach: dict) -> Driver | None:
    """The driver of a reach, or None for a reach publish runs itself."""
    if reach.get("kind") in INLINE_KINDS:
        return None
    for d in DRIVERS:
        if d.kind == reach.get("kind") and d.matches(reach):
            return d
    raise ValueError(f"reach {reach.get('id')}: no driver runs a {reach.get('kind')} reach"
                     + (f" from {reach['flow_source']}" if reach.get("flow_source") else "")
                     + f" (fdmr_runner.drivers; the driven kinds: {sorted({d.kind for d in DRIVERS})})")


# Whose flows a reach driven by an external model publishes (#180): the
# reach's `flows` in region.toml. "external" (the default), the flow source's,
# with our own solver beside it where its driver has a shadow (SHADOWS); or
# "ours", our own solver's, from the same inputs.
FLOWS = ("external", "ours")


def flows(reach: dict) -> str:
    """A reach's `flows` switch, checked."""
    v = reach.get("flows", "external")
    if v not in FLOWS:
        raise ValueError(f"reach {reach.get('id')}: flows = {v!r}; it is one of {list(FLOWS)}")
    if v == "ours" and not reach.get("flow_source"):
        raise ValueError(f"reach {reach.get('id')}: flows = 'ours' needs an external flow_source to run ours from")
    return v


def reach_of(rdir: Path, driver: str) -> dict | None:
    """The region's first reach `driver` runs, or None (no region.toml, or no such reach)."""
    p = Path(rdir) / "region.toml"
    if not p.exists():
        return None
    for r in tomllib.loads(p.read_text(encoding="utf-8")).get("reaches", []):
        if r.get("kind") not in INLINE_KINDS and driver_of(r).name == driver:
            return r
    return None


def order(reaches: list[dict], handoffs: list[dict]) -> list[dict]:
    """The reaches in the water's order: each after every reach that hands it
    water ([[handoffs]]), and among those the handoffs leave unordered, the
    cheaper driver's first, then as region.toml lists them."""
    pos = {r["id"]: i for i, r in enumerate(reaches)}
    if len(pos) != len(reaches):
        raise ValueError("duplicate reach id")
    # Index both directions once. Multiple handoffs between the same two
    # reaches represent a single scheduling dependency.
    pending = [0] * len(reaches)
    downstream = [set() for _ in reaches]
    for h in handoffs:
        source, target = pos.get(h.get("from")), pos.get(h.get("to"))
        if source is not None and target is not None and target not in downstream[source]:
            downstream[source].add(target)
            pending[target] += 1

    def priority(i: int) -> tuple[int, int]:
        driver = driver_of(reaches[i])
        return (driver.cost if driver else 0, i)

    # Newly available reaches compete immediately with any pending ones.
    # Sorting whole generations would postpone a cheap downstream step.
    ready = [priority(i) for i, count in enumerate(pending) if not count]
    heapq.heapify(ready)
    out = []
    while ready:
        _, i = heapq.heappop(ready)
        out.append(reaches[i])
        for target in downstream[i]:
            pending[target] -= 1
            if pending[target] == 0:
                heapq.heappush(ready, priority(target))
    if len(out) < len(reaches):
        blocked = sorted(rid for rid, i in pos.items() if pending[i])
        raise ValueError(f"the handoffs go round in a circle among {blocked}")
    return out


def driven(rdir: Path) -> list[tuple[Driver, dict]]:
    """A region's driven reaches, in the water's order, each with its driver."""
    d = tomllib.loads((Path(rdir) / "region.toml").read_text(encoding="utf-8"))
    out = []
    for r in order(d.get("reaches", []), d.get("handoffs", [])):
        dr = driver_of(r)
        if dr:
            out.append((dr, r))
    return out
