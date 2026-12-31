"""The open-data network driver (#23): a channel network built from open data
(`fdmr_runner.network_build`) as our solver's network, forcing and start,
with its gates operated by their published rules.

A driver translates one source's inputs into the block contract's language
(docs/contract.md), as the DSM2 driver does for DWR's inputs
(`fdmr_plugins.dsm2.driver`, #126): SI units, levels on the network's stated
datum, times in seconds since 1970 UTC, the network and run of
`fdmr_plugins.tidal_network`. Nothing past this edge sees where they came from.

**What is read** (the region's `<network>.toml` and the built `<network>.json`):

- **Channels**: each built channel, its length and its section at every
  computational point, joined at its two junctions, with the network's
  Manning's n, or a channel's own where the region gives one (its
  parts.toml, or a block carved out of the network: `fdmr_plugins.carve`,
  #178), as its dispersion factor for the salt.
- **Junctions**: a `stage` junction's level is set from its station's
  measured level (its forecast after the last reading, where it has one); an
  `inflow` junction takes its gauge's discharge (`lag_h` later, for a gauge
  upstream of the junction), or the sum of several gauges' (a list, #194),
  each times its `scale` if it has one (-1: a gauged withdrawal, such as
  the flow let out to a lake behind locks, #195). Each series is read through
  `series(source, site, quantity, t0, t1)` (the local store, or the agency
  directly) and taken at each step's end, linear between readings (across a
  gap of at most `GAP_S`), a flow
  weighted over the step as the scheme applies it (theta at the step's end,
  the rest at its start).
  For `modelled_runoff` the weather adapter already routed the rain
  into discharge. Never apply a second catchment calculation.
  A `diversion` names a dated external flow record and its travel time
  to an unforced junction. Its integrated volumes enter on the same clock.
- **Gates**: each joins two junctions as a structure of devices
  (`fdmr_math::saint_venant::Gate`), its settings set before each step by its
  rule (`rules`).
- **Pools** (#153): each built pool (water beside the channels that stores
  the tide) is the solver's pool (`fdmr_math::saint_venant::Pool`) on its
  junction: a basin of its measured area at every level from its bed, joined
  through one opening passing C sqrt(2 g dh) both ways (`opening_m2`, C).
  The solver's elements are the pools, then the gates.
- **The start**: every node and point at the mean of the set levels over the
  first day, at rest, each set level eased in from there over its first
  EASE_S. Optional `steady_from` selects an ungated inflow's connected
  component for equilibration at its initial discharge (`initial`).
  The run's first `spin_up_s` settle it and are not judged.
- **Intakes** (#195): where water is taken in for drinking or for the
  land, placed as stations are; with salt, the run gives each one's
  concentration (`intakes_c`), what is asked of an intake at risk of salt.
- **Gates' salt limits** (#195): a gate whose rule names a `salt_limit`
  has its control points placed as stations are; with salt carried, the
  rule is told the highest concentration there a step before (`observed`).
- **Stations**: each placed on its channel's nearest computational point
  (for the level), and at its own distance along that channel (for a
  substance, `stations_x`, carried in cells shorter than the points'
  spacing, #195):
  the nearest channel, within STATION_OFF_M of its line (or the station's
  own `off_m`, for one in a wide water off the channel's line) or inside its
  section's banks there (`banks_m`: a wide estuary's line may run along one
  shore, its water reaching kilometres to the other).
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

import fdmr_geo
from fdmr_plugins.tidal_network import Network, Run, points_from

from . import rules as gate_rules
from .forcing import on_steps, stamp

GAP_S = {"water_level": 6 * 3600, "discharge": 72 * 3600}  # the longest gap in readings drawn across (FDMR's choice: a tide's level cannot be guessed over half a day; a river's flow changes over days, and a gauge may be out for a day or two)
STATION_OFF_M = 1500.0  # a station this far off a channel's line, at most, unless inside its section's banks (FDMR's choice, as before #194)
SPIN_UP_S = 2 * 86_400  # a run's first two days settle its start (FDMR's choice: the network fills from rest in about a tide)
EASE_S = 6 * 3600  # each set level is eased in from the start's level over this, inside the spin-up (FDMR's choice: half a tide; a 5 m tide set at once on water at rest dried a channel, #195)


@dataclass
class Gate:
    id: str
    from_node: int
    to_node: int
    cfg: dict
    devices: list  # the binding's device specs at the start
    rule: object


@dataclass
class Driven:
    """A network driven over a window: the solver's network and run, its gates
    and their rules, and where each station lies."""

    net: Network
    run: Run
    gates: list[Gate]
    stations: dict  # site -> (channel, point index)
    datum: str
    notes: list[str] = field(default_factory=list)
    series: dict = field(default_factory=dict)  # every series read, by (site, quantity): (times, values)
    intakes: dict = field(default_factory=dict)  # intake id -> (channel, point index)
    dispersion_factor: list = field(default_factory=list)  # each channel's, times the network's dispersion length (#178)
    stations_x: dict = field(default_factory=dict)  # site or intake id -> (channel, distance along it, m)
    controls: dict = field(default_factory=dict)  # gate id -> [(channel, distance along it, m)]: its salt limit's points
    gate_stages: dict = field(default_factory=dict)  # boundary-only trigger site -> stage node

    @property
    def first_gate(self) -> int:
        """The first gate's element number: the pools come first."""
        return len(self.net.pools)


def load(region_dir: Path, name: str) -> tuple[dict, dict]:
    import json

    cfg = tomllib.loads((Path(region_dir) / f"{name}.toml").read_text(encoding="utf-8"))
    built = json.loads((Path(region_dir) / f"{name}.json").read_text(encoding="utf-8"))
    return cfg, built


def sections_at(built: dict, start: int) -> dict:
    """Use one survey vintage for the entire run, including its warm-up.

    The number and relative positions of sections must stay fixed. A
    historical route can have a different length on that same grid.
    """
    from datetime import datetime

    selected = []
    for c in built["channels"]:
        vintage = c.get("section_vintage")
        if vintage:
            when = datetime.fromisoformat(vintage["from_utc"])
            if when.tzinfo is None or when.utcoffset().total_seconds() != 0:
                raise ValueError("section vintage must use UTC")
            prior = vintage["earlier"]
            # If a former length is present, compare positions as fractions
            # of each route. Never combine old areas with modern distances.
            old = [s["at_m"] for s in prior]
            new = [s["at_m"] for s in c["sections"]]
            if "length_m" in vintage:
                a, b = vintage["length_m"], c["length_m"]
                if not (a > 0 and b > 0 and old and new and old[-1] == a and new[-1] == b):
                    raise ValueError("invalid section vintage length")
                old = [round(x / a, 8) for x in old]
                new = [round(x / b, 8) for x in new]
            if old != new:
                raise ValueError("section vintages must share the same grid")
            if start < when.timestamp():
                c = dict(c, sections=prior)
                if "length_m" in vintage:
                    c["length_m"] = vintage["length_m"]
                    if "length_basis" in vintage:
                        c["length_basis"] = vintage["length_basis"]
        selected.append(c)
    return dict(built, channels=selected)


def inflows(junction: dict) -> list[dict]:
    """A junction's inflow gauges: one, or several whose flows are summed
    (a river with no gauge of its own where it enters, gauged on its
    tributaries and above them, #194)."""
    i = junction.get("inflow")
    sources = [] if i is None else list(i) if isinstance(i, list) else [i]
    for src in sources:
        if src.get("modelled_runoff") and "catchment" in src:
            raise ValueError("choose stored runoff or local catchment routing, not both")
    return sources


def drive(region_dir: Path, name: str, series, start: int, steps: int, manning: float | None = None,
          now: int | None = None) -> Driven:
    """The network over `steps` of its time step from `start` (UTC), its
    forcing read through `series`. With `now` (a live run reaching past it):
    a level station with no forecast of its own takes its `forecast_from`
    station's forecast after its last reading, moved by the two stations'
    mean difference over the day before (their tides differ a little); with
    a `quantity` named there (such as NOAA's `tide_prediction`, #194), that
    series after the last reading, moved by its mean difference from the
    readings over the day before (the river's and the weather's part,
    persisted); a discharge past its last reading and forecast is held at its last value.
    Each is said in the run's `notes`."""
    cfg, built = load(region_dir, name)
    built = sections_at(built, start)
    net_cfg = cfg["network"]
    dt, theta = float(net_cfg["dt_s"]), float(net_cfg["theta"])
    n = float(manning if manning is not None else net_cfg["manning"])
    junctions = [j["id"] for j in cfg["junctions"]]
    node = {j: k for k, j in enumerate(junctions)}
    # Channels with values of their own (#178): the region's parts.toml and its carved blocks.
    from fdmr_plugins import carve

    reach = carve.reach_of_network(region_dir, name)
    own = carve.channel_values(region_dir, reach) if reach else {}
    channels = []
    for c in built["channels"]:
        secs = [(s["z"], s["w"], s["p"]) for s in c["sections"]]
        channels.append((node[c["from"]], node[c["to"]], float(c["length_m"]), float(own.get(c["id"], {}).get("manning", n)), secs))
    times = start + dt * np.arange(steps + 1, dtype=np.int64)
    read: dict = {}
    notes: list[str] = []
    for cid, v in own.items():
        notes.append(f"channel {cid}: its own " + ", ".join(f"{k} {x:g}" for k, x in sorted(v.items()))
                     + " (#178: the region's parts.toml or a block carved out of the network)")

    def get(src: dict, quantity: str) -> np.ndarray:
        lag = int(src.get("lag_h", 0) * 3600)  # a gauge upstream: its readings arrive this much later
        rows = series(src["source"], src["site"], quantity, int(times[0]) - 2 * 86_400 - lag, int(times[-1]) + 3600 - lag)
        rows = [(t + lag, v) for t, v in rows]
        if quantity == "discharge" and src.get("modelled_runoff"):
            # The weather adapter can be ahead of the sea-level clock.
            # Only its forecast may extend a run beyond the join.
            if now is not None:
                rows = [(t, v) for t, v in rows if t <= now]
            if not rows:
                raise ValueError(f"{src['site']}: no routed discharge history")
            notes.append(f"{src['site']} discharge comes from modelled rainfall and runoff.")
        if src.get("forecast"):
            last = rows[-1][0] if rows else -1
            rows = rows + [r for r in series(src["source"], src["site"], f"{quantity}_forecast", last, int(times[-1]) + 3600)
                           if r[0] > last]
        if now is not None and rows and rows[-1][0] < times[-1] and src.get("forecast_from"):
            other = src["forecast_from"]
            last = rows[-1][0]
            # Another station's measured level and its forecast; or, naming a
            # `quantity` (a tide prediction, #194), that series for both.
            then, ahead_q = (other["quantity"], other["quantity"]) if "quantity" in other else (quantity, f"{quantity}_forecast")
            mine = [v for t, v in rows if t > last - 86_400]
            theirs = [v for t, v in series(other["source"], other["site"], then, last - 86_400, last + 1)]
            if mine and theirs:
                shift = float(np.mean(mine) - np.mean(theirs))
                ahead = [(t, v + shift) for t, v in series(other["source"], other["site"], ahead_q, last,
                                                            int(times[-1]) + 3600) if t > last]
                rows = rows + ahead
                what = f"{other['site']}'s {ahead_q.replace('_', ' ')}" if "quantity" in other else f"{other['site']}'s forecast"
                notes.append(f"{src['site']} {quantity}: after its last reading, {what}"
                             f" moved by {shift:+.2f} (their mean difference over the day before)")
        if now is not None and quantity == "discharge" and rows and rows[-1][0] < times[-1]:
            last_t, last_v = rows[-1]
            # A long constant forecast is not a gap between observations.
            # Preserve the original gap limit up to the issue and every observed interval.
            if now - last_t > GAP_S[quantity]:
                raise ValueError(f"{src['site']}: last flow is too old to hold")
            end = int(times[-1])
            rows = rows + [(t, last_v) for t in range(max(last_t, now), end, 86_400) if t > last_t]
            rows.append((end, last_v))
            notes.append(f"{src['site']} discharge: held at its last value ({last_v:.0f} m3/s) after {stamp(last_t)}")
        read[(src["site"], quantity)] = rows
        return on_steps(times, rows, f"{src['site']} {quantity}", GAP_S[quantity])

    def get_catchment_runoff(src: dict) -> np.ndarray:
        """Storm runoff + baseflow (m3/s) for an ungauged catchment driven by precipitation."""
        from fdmr_plugins.river_routing import runoff as rr_runoff

        cat = src["catchment"]
        base_q = float(cat.get("base_m3_s", 0.0))
        q_name = src.get("quantity", "precipitation")
        spin_s = 10 * 86_400
        t_start_h = (int(times[0]) - spin_s) // 3600 * 3600
        t_end_h = (int(times[-1]) + 3600) // 3600 * 3600
        n_hours = max(1, (t_end_h - t_start_h) // 3600)
        rows = series(src["source"], src["site"], q_name, t_start_h - 86_400, t_end_h + 86_400)
        rain_h = np.zeros(n_hours, dtype=float)
        if rows:
            if q_name == "precipitation_24h":
                for rt, rv in rows:
                    if rv is not None and math.isfinite(rv) and rv >= 0.0:
                        i0 = max(0, (int(rt) - 86_400 - t_start_h) // 3600)
                        i1 = min(n_hours, (int(rt) - t_start_h) // 3600)
                        if i0 < i1:
                            rain_h[i0:i1] = float(rv) / 24.0
            else:
                for rt, rv in rows:
                    if rv is not None and math.isfinite(rv) and rv >= 0.0:
                        ih = (int(rt) - 3600 - t_start_h) // 3600
                        if 0 <= ih < n_hours:
                            rain_h[ih] += float(rv)
        elif not src.get("optional", False):
            raise ValueError(f"{src['site']} {q_name}: no precipitation readings for catchment runoff")
        else:
            notes.append(f"{src['site']} {q_name}: no precipitation readings; catchment held at baseflow ({base_q:.1f} m3/s)")

        s_mm = rr_runoff.retention_mm(float(cat["cn_avg"]))
        ro_mm = rr_runoff.storm_runoff(rain_h.tolist(), lambda _i: s_mm)
        lag_h = float(cat["lag_h"]) if "lag_h" in cat else rr_runoff.lag_hours(
            float(cat["flow_length_m"]), float(cat["slope_pct"]), float(cat["cn_avg"])
        )
        q_storm = np.asarray(rr_runoff.flow_m3s(ro_mm, float(cat["area_km2"]), lag_h, step_h=1.0), dtype=float)
        q_tot = q_storm + base_q
        if "max_flow_m3_s" in cat:
            cap = float(cat["max_flow_m3_s"])
            queued_m3 = 0.0
            capped = np.zeros_like(q_tot)
            for idx_h, qh in enumerate(q_tot):
                avail_m3_s = qh + queued_m3 / 3600.0
                sent = min(cap, avail_m3_s)
                queued_m3 = max(0.0, (avail_m3_s - sent) * 3600.0)
                capped[idx_h] = sent
            q_tot = capped
        hr_times = t_start_h + 3600.0 * np.arange(n_hours, dtype=float)
        read[(src["site"], q_name)] = rows
        return np.interp(times.astype(float), hr_times, q_tot)

    stage, inflow = [], []
    first_flow = {}
    for j in cfg["junctions"]:
        if "stage" in j:
            stage.append((node[j["id"]], get(j["stage"], "water_level")[1:].tolist()))
        if "inflow" in j:
            q = sum(
                float(src.get("scale", 1.0)) * (get_catchment_runoff(src) if "catchment" in src else get(src, "discharge"))
                for src in inflows(j)
            )
            first_flow[node[j["id"]]] = float(q[0])
            inflow.append((node[j["id"]], (theta * q[1:] + (1 - theta) * q[:-1]).tolist()))
        if "diversion" in j:
            from .diversion import route, series as operation_record

            if "inflow" in j or "stage" in j:
                raise ValueError("a routed diversion needs its own unforced junction")
            src = j["diversion"]
            filename = src["file"]
            if Path(filename).name != filename or not filename.endswith(".csv"):
                raise ValueError("diversion record must name a local CSV file")
            lag = float(src.get("lag_h", 0))
            record = operation_record(Path(region_dir) / filename)
            initial, added = route(*record, times, lag)
            if initial or np.any(added):
                first_flow[node[j["id"]]] = initial
                inflow.append((node[j["id"]], added.tolist()))
                notes.append(f"{j['id']} receives the recorded diversion in {filename} with {lag:g} hours of travel")
    notes.insert(0, f"levels set at {len(stage)} junctions and river discharges at {len(inflow)}, from the configured boundaries")

    gates = []
    for k, g in enumerate(cfg.get("gates", [])):
        rule = gate_rules.make(g, series, times)
        gates.append(Gate(g["id"], node[g["from"]], node[g["to"]], g, rule.devices(), rule))

    z0_global = float(np.mean([np.mean(s[: max(1, int(86_400 / dt))]) for _, s in stage])) if stage else 0.0
    # Group nodes into open-water components at t=0 (channels plus open storm barriers,
    # excluding discharge/target-level sluices) so sluice-regulated lakes and canal boezems
    # start at their sluices' target level rather than mean sea level.
    parent = list(range(len(junctions)))

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(a: int, b: int) -> None:
        ra, rb = _find(a), _find(b)
        if ra != rb:
            parent[rb] = ra

    for u_nd, v_nd, *_ in channels:
        _union(u_nd, v_nd)
    for g in gates:
        if g.cfg.get("rule") in ("close-at-level", "dated-culvert"):
            _union(g.from_node, g.to_node)

    comp_stages: dict[int, list[float]] = {}
    day1_n = max(1, int(86_400 / dt))
    for k_nd, s in stage:
        comp_stages.setdefault(_find(k_nd), []).append(float(np.mean(s[:day1_n])))
    comp_targets: dict[int, list[float]] = {}
    for g in gates:
        if hasattr(g.rule, "target_at"):
            comp_targets.setdefault(_find(g.from_node), []).append(float(g.rule.target_at(float(times[0]))))

    node_z0 = [
        float(np.mean(comp_stages[c]))
        if (c := _find(i)) in comp_stages
        else (float(np.mean(comp_targets[c])) if c in comp_targets else z0_global)
        for i in range(len(junctions))
    ]
    ease = np.minimum(1.0, (times[1:] - times[0]) / EASE_S)
    stage = [(k, (node_z0[k] + ease * (np.asarray(s) - node_z0[k])).tolist()) for k, s in stage]
    chan_init = [([0.5 * (node_z0[c[0]] + node_z0[c[1]])] * len(c[4]), [0.0] * len(c[4])) for c in channels]
    pool_cfg = {p["id"]: p for p in cfg.get("pools", [])}
    pools = []
    pool_z0 = []
    for p in built.get("pools", []):
        c = float(pool_cfg[p["id"]]["opening_m2"])
        top = max(float(net_cfg["top"]), p["bed"] + 1.0)
        j_idx = node[p["junction"]]
        pools.append((([p["bed"], top], [float(p["area_m2"])] * 2), [(j_idx, c, c, -1, [])], -1))
        pool_z0.append(node_z0[j_idx])
    el_init = [[pz, 0.0] for pz in pool_z0] + [[0.0] * (1 + len(g.devices)) for g in gates]
    net = Network(len(junctions), channels, pools, [], junctions, [c["id"] for c in built["channels"]],
                  [p["id"] for p in built.get("pools", [])], [g.id for g in gates])
    run = Run(int(start), dt, steps, theta, stage, inflow, [], (node_z0, chan_init, el_init))

    if "steady_from" in net_cfg:
        from .initial import equilibrate

        head = net_cfg["steady_from"]
        if head not in node or node[head] not in first_flow:
            raise ValueError(f"steady_from must name an inflow junction: {head}")
        members = [j for j in range(len(node)) if _find(j) == _find(node[head])]
        days = equilibrate(net, run, gates, members, first_flow)
        notes.append(f"{head} component initialized at steady flow after {days} days of constant boundary forcing")

    stations, along = {}, {}
    for s in cfg.get("stations", []):
        stations[s["site"]] = place(built["channels"], s)
        along[s["site"]] = place_along(built["channels"], s)
    intakes = {}
    for i in cfg.get("intakes", []):
        intakes[i["id"]] = place(built["channels"], {**i, "site": i["id"]})
        along[i["id"]] = place_along(built["channels"], {**i, "site": i["id"]})
    controls = {g["id"]: [place_along(built["channels"], {**p, "site": f"{g['id']} salt limit"})
                          for p in g["salt_limit"]["at"]] for g in cfg.get("gates", []) if "salt_limit" in g}
    triggers = {x["station"] for g in gates for x in g.cfg.get("close_at", [])}
    # A stage boundary need not also be an interior validation station. Supply
    # its actual (ramped, datum-adjusted) boundary series to the gate controller.
    gate_stages = {j["stage"]["site"]: node[j["id"]] for j in cfg["junctions"]
                   if "stage" in j and j["stage"]["site"] in triggers - stations.keys()}
    return Driven(net, run, gates, stations, built["datum"], notes, read, intakes,
                  gate_stages=gate_stages,
                  dispersion_factor=[float(own.get(c["id"], {}).get("dispersion_factor", 1.0)) for c in built["channels"]],
                  stations_x=along, controls=controls)


def place(channels: list[dict], station: dict) -> tuple[int, int]:
    """A station's channel and computational point: the nearest channel whose
    water it is in (module docstring), and its nearest point there."""
    best = None
    for ci, c in enumerate(channels):
        line = [tuple(p) for p in c["coords"]]
        _, _, off, along_m = fdmr_geo.nearest_on_line(line, (station["lon"], station["lat"]))
        m = len(c["sections"])
        k = int(round(along_m / fdmr_geo.along(line)[-1] * (m - 1)))
        sec = c["sections"][k]
        half = sec.get("bank_to_bank_m", 0.0) / 2.0  # a section built before banks_m was kept: half its width
        reach = max(float(station.get("off_m", STATION_OFF_M)), *(abs(b) for b in sec.get("banks_m", [-half, half])))
        if off <= reach and (best is None or off < best[0]):
            best = (off, ci, k)
    if best is None:
        raise ValueError(f"station {station['site']} is in no channel's water (off every line by more than"
                         f" {STATION_OFF_M:.0f} m and outside every section's banks)")
    return best[1], best[2]


def place_along(channels: list[dict], station: dict) -> tuple[int, float]:
    """A station's channel (as `place` finds it) and its distance along it,
    m, on the channel's own length."""
    ci, _ = place(channels, station)
    c = channels[ci]
    line = [tuple(p) for p in c["coords"]]
    _, _, _, along_m = fdmr_geo.nearest_on_line(line, (station["lon"], station["lat"]))
    return ci, float(along_m / fdmr_geo.along(line)[-1] * c["length_m"])


def solver(d: Driven, tolerance: float = 1e-4):
    import fdmr_py

    gates = [(g.from_node, g.to_node, g.devices, 0) for g in d.gates]
    return fdmr_py.SaintVenant(d.net.nodes, d.net.channels, d.net.pools, [], [], d.run.initial, d.run.dt, d.run.steps,
                               d.run.theta, tolerance, d.run.stage, d.run.inflow, [], gates, [])


def simulate(d: Driven, every: int = 1, watch=None, salt: dict | None = None, series=None, channels: bool = False) -> dict:
    """Run our solver over the window, each gate set by its rule before each
    step from the water of the step before. Returns, every `every` steps,
    the times, node levels (records, nodes), channel end flows (records,
    channels, 2), each station's level, and each gate's settings. With
    `salt` (the network's `[salt]`, its series read through `series`), the
    substance is carried on the water too (`salt.Salt`) and each station's
    concentration returned (`stations_c`). With `channels`, every channel's
    mean level (`ch_level`, m), mean area (`ch_area`, its water over its
    length, m2) and, with `salt`, mean concentration (`ch_conc`), each
    (records, channels). With pools (#153): each pool's level (`pool_z`) and
    opening flow into it (`pool_q`), and with `salt` its concentration
    (`pool_c`), each (records, pools)."""
    sv = solver(d)
    carry = None
    if salt is not None:
        from .salt import Salt

        p0 = points_from(np.array([sv.points()]), d.net.channels)
        first, pool_at = element_columns(d)
        e0 = np.array(sv.elements())
        carry = Salt(d, salt, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])
        at_c = {s: np.empty(d.run.steps // every) for s in d.stations}
        at_i = {s: np.empty(d.run.steps // every) for s in d.intakes}
    n_rec = d.run.steps // every
    times = np.empty(n_rec, dtype=np.int64)
    zs = np.empty((n_rec, d.net.nodes))
    qs = np.empty((n_rec, len(d.net.channels), 2))
    at = {s: np.empty(n_rec) for s in d.stations}
    settings = {g.id: [] for g in d.gates}
    levels = {s: float(d.run.initial[0][0]) for s in d.stations}
    stage_series = dict(d.run.stage)
    trigger_series = {s: stage_series[k] for s, k in d.gate_stages.items()}
    nch = len(d.net.channels)
    lengths = np.array([c[2] for c in d.net.channels])
    if channels:
        ch_level, ch_area = np.empty((n_rec, nch)), np.empty((n_rec, nch))
        ch_conc = np.empty((n_rec, nch)) if salt is not None else None
    n_pools = len(d.net.pools)
    gate_cols, pool_cols = element_columns(d)
    gate_q = np.empty((n_rec, len(d.gates)))
    if n_pools:
        pool_z, pool_q, pool_vol = np.empty((n_rec, n_pools)), np.empty((n_rec, n_pools)), np.empty((n_rec, n_pools))
        pool_c = np.empty((n_rec, n_pools)) if salt is not None else None
    node_z = list(d.run.initial[0])
    for i in range(d.run.steps):
        t = d.run.t0 + (i + 1) * d.run.dt
        for site, values in trigger_series.items():
            levels[site] = float(values[i])
        params = []
        for k, g in enumerate(d.gates):
            if carry is not None and g.id in d.controls:
                g.rule.observed = max(carry.tr.at(c, x) for c, x in d.controls[g.id])
            vals = g.rule.settings(t, node_z, levels, g)
            params += [(d.first_gate + k, j, v) for j, v in enumerate(vals)]
            if (i + 1) % every == 0:
                settings[g.id].append(vals)
        sv.step(params, [])
        node_z = sv.node_levels()
        pts = points_from(np.array([sv.points()]), d.net.channels)
        for s, (c, p) in d.stations.items():
            levels[s] = float(pts.z[c][0, p])
        if carry is not None:
            e = np.array(sv.elements())
            carry.step(i, pts.volume[0], np.array(sv.end_flows()).reshape(-1, 2), [float(e[k]) for k in first],
                       pools=[(float(e[q]), float(e[v])) for q, v in pool_at])
        if (i + 1) % every == 0:
            r = (i + 1) // every - 1
            times[r] = t
            zs[r] = node_z
            qs[r] = np.array(sv.end_flows()).reshape(-1, 2)
            if channels:
                ch_level[r] = [float(np.mean(z[0])) for z in pts.z]
                ch_area[r] = pts.volume[0] / lengths
                if carry is not None:
                    ch_conc[r] = [float(np.mean(carry.tr.channel_conc(c))) for c in range(nch)]
            for s in d.stations:
                at[s][r] = levels[s]
                if carry is not None:
                    at_c[s][r] = carry.tr.at(*d.stations_x[s]) if s in d.stations_x else carry.at(*d.stations[s])
            if carry is not None:
                for s, where in d.intakes.items():
                    at_i[s][r] = carry.tr.at(*d.stations_x[s]) if s in d.stations_x else carry.at(*where)
            if n_pools or gate_cols:
                e = np.array(sv.elements())
                if gate_cols:
                    gate_q[r] = [float(e[k]) for k in gate_cols]
                if n_pools:
                    pool_z[r] = [float(e[q - 1]) for q, _ in pool_cols]
                    pool_q[r] = [float(e[q]) for q, _ in pool_cols]
                    pool_vol[r] = [float(e[v]) for _, v in pool_cols]
                    if carry is not None:
                        pool_c[r] = carry.tr.cp
        if watch is not None:
            watch(i, sv)
    out = {"times": times, "node_z": zs, "end_q": qs, "stations": at, "gates": settings, "gate_q": gate_q}
    if channels:
        out.update(ch_level=ch_level, ch_area=ch_area, **({"ch_conc": ch_conc} if ch_conc is not None else {}))
    if n_pools:
        out.update(pool_z=pool_z, pool_q=pool_q, pool_vol=pool_vol, **({"pool_c": pool_c} if pool_c is not None else {}))
    if carry is not None:
        out["stations_c"] = at_c
        out["intakes_c"] = at_i
        out["salt_substeps"] = carry.tr.substeps
    return out


def element_columns(d: Driven) -> tuple[list[int], list[tuple[int, int]]]:
    """Where, in the solver's `elements()` (each element's unknowns, then the
    water it holds), each gate's flow is, and each pool's opening flow (into
    the pool) and water held. A pool's unknowns: its level and its one
    opening's flow; a gate's: its flow and its devices' flows."""
    cols, pool_at, k = [], [], 0
    for _ in d.net.pools:
        pool_at.append((k + 1, k + 2))
        k += 3
    for g in d.gates:
        cols.append(k)
        k += 2 + len(g.devices)
    return cols, pool_at


def spin_up_steps(d: Driven) -> int:
    return int(math.ceil(SPIN_UP_S / d.run.dt))
