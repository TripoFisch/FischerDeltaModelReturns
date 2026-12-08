"""The layered salt-wedge block (#179, docs/design/salt-wedge.md) on the
Rhine-Meuse network, against Rijkswaterstaat's sensors at their own levels,
beside the single-layer network.

Runs:
- **single**: the whole network with its single-layer chloride (the plain
  run: `fdmr_plugins.open_network` with its fitted dispersion length);
- **layered**: the Nieuwe Waterweg, the Nieuwe Maas to the cut and the Oude
  Maas to the Spui carved out as the layered block (`fdmr_plugins.layered`),
  2 or 3 layers (or 1), coupled to the rest of the network each step and
  iterated at the ports.

Its forcing is the network's (Hoek van Holland's level, the rivers'
discharges, the Haringvliet sluices' rule). At the sea, each layer takes
Hoek van Holland's chloride from the sensor in it, the layers split midway
between the sensors (2.5, 4.5 and 9 m below NAP): at 6.75 m for two layers,
at 3.5 and 6.75 m for three (FDMR's choice). The wind is KNMI's hourly wind at
Hoek van Holland (station 330, ref:knmi_uurgegevens). Chloride is carried as
salinity in the block (S = 1.80655 Cl, the region's `knudsen-chlorinity`)
and as chloride in the network.

Scores, per sensor at its own level (the model's value is the salinity of
the layer the sensor is in): RMSE, mean error, Willmott's skill, median
and 95th percentile against the measured; the same on windy days (the third
of the days with the most wind, by the day's mean speed) and calm days apart;
per station, the stratification (deepest sensor less shallowest) and the
depth mean. The single layer gives every sensor at a station the same value.

    python tools/validation/salt_wedge/experiment.py cut --cache <dir>
    python tools/validation/salt_wedge/experiment.py fit --train 2018-08-01 --test 2022-08-01 --days 14 --cache <dir>

`fit` sets c_i, E and k_s for 2 and 3 layers on the training fortnight (the
median RMSE over the block's sensors), then scores 1, 2 and 3 layers and the
single layer on the test fortnight, held out, at both cuts. Results go to
`results.json` beside this script; the data stay in `--cache`.
"""

from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tools" / "validation" / "rhine_meuse_tidal"))
sys.path.insert(0, str(HERE))

import check as network_check  # noqa: E402
import profiles  # noqa: E402

from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import Network, Run, points_from  # noqa: E402

REGION = ROOT / "regions" / "rhine-meuse"
NETWORK = "tidal"
OUT = HERE / "results.json"
# The block's channels (#153 cut the Nieuwe Maas in three and the Oude Maas
# in two, at the junctions of the port's basins, the Hollandsche IJssel and
# the Hartelkanaal): the Nieuwe Waterweg, the Nieuwe Maas to the Kinderdijk
# node, the Oude Maas to the Spui's top, and the Hollandsche IJssel, a dead
# end off the Nieuwe Maas (left in the network on a port of the block, the
# port's coupling failed to converge in its small closed water). At a cut
# below Kinderdijk, the Nieuwe Maas's last piece and the Hollandsche IJssel
# (`ABOVE_CUT`) stay in the network.
BLOCK = ["nieuwe-waterweg-mouth", "nieuwe-waterweg", "nieuwe-maas-west", "nieuwe-maas", "nieuwe-maas-east",
         "oude-maas-west", "oude-maas-spijkenisse", "hollandsche-ijssel"]
ABOVE_CUT = {"nieuwe-maas-east", "hollandsche-ijssel"}
CLOSED = {"gouda"}  # the Hollandsche IJssel's end at Gouda's locks: a wall in the block
SAME = {"maeslant-inner": "maeslant"}  # the Maeslant barrier, open: one water in the block (shut only in storms)
SPLIT = "nieuwe-maas"  # the channel a cut below the Kinderdijk node splits
BEFORE_SPLIT = ["nieuwe-waterweg-mouth", "nieuwe-waterweg", "nieuwe-maas-west"]  # Hoek van Holland to SPLIT's start


def block_channels(cut_km: float | None) -> list[str]:
    """The block's channels at the Kinderdijk node (no cut) or at a cut below it."""
    return list(BLOCK) if cut_km is None else [c for c in BLOCK if c not in ABOVE_CUT]
SEA_NODE = "hoek-van-holland"
SEA_SITE = "hoekvanholland"
SEA_SENSORS = [-250, -450, -900]  # cm below NAP, top first
SEA_INTERFACES = {1: [], 2: [-6.75], 3: [-3.5, -6.75]}  # m on NAP: midway between the sensors (FDMR's choice)
WIND_STATION = 330  # KNMI Hoek van Holland
KNUDSEN = 1.80655  # S = 1.80655 Cl (g/kg), the region's knudsen-chlorinity
SPIN_UP_S = 7 * 86_400  # the wedge forms from fresh water in a few days, reaching Brienenoord in 6 (FDMR's choice)
DX = 200.0  # the block's cells, m (FDMR's choice: half the design's 100 m, for the fits' cost)
# Sensors scored: site -> (lon, lat, levels in cm on NAP), from Rijkswaterstaat's catalogue.
SENSORS = {
    "rotterdam.lekhaven": (4.4296, 51.9041, [-250, -500, -700]),
    "rotterdam.brienenoordbrug": (4.5425, 51.9053, [-250, -650]),
    "spijkenisse.oudemaas.brug": (4.3399, 51.8596, [-250, -450, -900]),
    "spijkenisse.beerenplaat": (4.4209, 51.8396, [-200]),
    "kinderdijk.lek": (4.626, 51.8883, [-500]),
}
CUT_STATIONS = ["hoekvanholland", "spijkenisse.oudemaas.brug", "rotterdam.lekhaven", "rotterdam.brienenoordbrug"]
CUT_RATIO = 1.1  # a day is mixed top to bottom when its median deep / shallow chloride is at most this (FDMR's choice)
CUT_DAYS = 0.95  # and the water is mixed on nearly all days: at least this share (FDMR's choice)
# Searched one at a time, in this order, the rest held (FDMR's choice). The interfacial
# friction from the field values Krvavica et al. 2016 gather (p. 22, ref:krvavica2016efm):
# 1.6e-4 (Glomma), 5e-4 (Fraser, a macrotidal wedge like this one), 2e-3 (Jadro), and their
# own fitted 7e-5 to 1.6e-3; started at the Fraser's.
GRID = {"interfacial": [1e-4, 5e-4, 2e-3], "exchange": [1e-5, 1e-4, 1e-3], "entrainment": [0.0, 1e-4, 1e-3],
        "instability_exchange": [0.0, 1e-3, 1e-2]}


def to_s(cl):
    return KNUDSEN * np.asarray(cl) / 1000.0


def to_cl(s):
    return np.asarray(s) / KNUDSEN * 1000.0


def day(s: str) -> int:
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())


class Sensors:
    """Rijkswaterstaat's chloride at each sensor's level, read once and kept."""

    def __init__(self, cache: Path):
        self.path = cache / "sensors.pkl"
        self.data = pickle.loads(self.path.read_bytes()) if self.path.exists() else {}

    def get(self, site: str, t0: int, t1: int) -> dict[int, tuple[np.ndarray, np.ndarray]]:
        for (s, a, b), by in self.data.items():  # a window already read that covers this one
            if s == site and a <= t0 and t1 <= b:
                return {d: (tv[(tv >= t0) & (tv <= t1)], v[(tv >= t0) & (tv <= t1)]) for d, (tv, v) in by.items()}
        key = (site, t0, t1)
        if key not in self.data:
            a = datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%d")
            b = datetime.fromtimestamp(t1, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            rows = profiles.fetch(site, "chloride", a, b)
            by: dict = {}
            for t, d, v in rows:
                by.setdefault(d, []).append((t, v))
            self.data[key] = {d: (np.array([r[0] for r in v], float), np.array([r[1] for r in v])) for d, v in by.items()}
            self.path.write_bytes(pickle.dumps(self.data))
        return self.data[key]


class Wind:
    """KNMI's hourly wind at a station, read once and kept."""

    def __init__(self, cache: Path):
        self.path = cache / "wind.pkl"
        self.data = pickle.loads(self.path.read_bytes()) if self.path.exists() else {}

    def series(self, t0: int, t1: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        from fdmr_adapters import knmi

        key = next(((s, a, b) for (s, a, b) in self.data if s == WIND_STATION and a <= t0 and t1 <= b), (WIND_STATION, t0, t1))
        if key not in self.data:
            self.data[key] = knmi.hourly_wind(WIND_STATION, t0 - 3600, t1 + 3600)
            self.path.write_bytes(pickle.dumps(self.data))
        r = [x for x in self.data[key] if t0 - 3600 <= x[0] <= t1 + 3600]
        return np.array([x[0] for x in r], float), np.array([x[1] for x in r]), np.array([x[2] for x in r])


def place(built: dict, lon: float, lat: float, channel_ids: list[str]) -> tuple[int, int]:
    """A place's nearest channel (index in `channel_ids`) and computational point."""
    import fdmr_geo

    chans = {c["id"]: c for c in built["channels"]}
    best = None
    for ci, cid in enumerate(channel_ids):
        c = chans[cid]
        line = [tuple(p) for p in c["coords"]]
        _, _, off, along_m = fdmr_geo.nearest_on_line(line, (lon, lat))
        if best is None or off < best[0]:
            m = len(c["sections"])
            best = (off, ci, int(round(along_m / fdmr_geo.along(line)[-1] * (m - 1))))
    return best[1], best[2]


def split(cfg: dict, built: dict, at_km: float) -> tuple[dict, dict]:
    """The network with `SPLIT` cut at the section nearest `at_km` along it
    from Hoek van Holland: its seaward part keeps the channel's id, its
    landward part becomes `<id>-upper`, joined at a new node `cut`."""
    import copy

    cfg, built = copy.deepcopy(cfg), copy.deepcopy(built)
    chans = {c["id"]: c for c in built["channels"]}
    c = chans[SPLIT]
    start_km = sum(float(chans[x]["length_m"]) for x in BEFORE_SPLIT) / 1000.0  # where the channel starts, from Hoek van Holland
    if not start_km < at_km < start_km + float(c["length_m"]) / 1000.0:
        raise ValueError(f"a cut at {at_km} km is not in {SPLIT} ({start_km:.1f}-{start_km + float(c['length_m']) / 1000:.1f} km)")
    at = np.array([s["at_m"] for s in c["sections"]])
    k = int(np.argmin(np.abs(at - (at_km - start_km) * 1000.0)))
    k = min(max(k, 1), len(at) - 2)
    s_cut = float(at[k])
    line = [tuple(p) for p in c["coords"]]
    along = layered._along(line)
    along = along * (float(c["length_m"]) / along[-1])
    j = int(np.searchsorted(along, s_cut))
    f = (s_cut - along[j - 1]) / max(along[j] - along[j - 1], 1e-9)
    mid = (line[j - 1][0] + f * (line[j][0] - line[j - 1][0]), line[j - 1][1] + f * (line[j][1] - line[j - 1][1]))
    lower = dict(c, to="cut", length_m=s_cut, coords=[list(p) for p in line[:j]] + [list(mid)],
                 sections=[dict(s) for s in c["sections"][: k + 1]])
    upper = dict(c, id=f"{SPLIT}-upper", **{"from": "cut"}, length_m=float(c["length_m"]) - s_cut,
                 coords=[list(mid)] + [list(p) for p in line[j:]],
                 sections=[dict(s, at_m=s["at_m"] - s_cut) for s in c["sections"][k:]])
    built["channels"] = [x for x in built["channels"] if x["id"] != SPLIT] + [lower, upper]
    cfg["junctions"] = cfg["junctions"] + [{"id": "cut", "lon": mid[0], "lat": mid[1]}]
    return cfg, built


# Rijkswaterstaat gives Millingen's discharge (the Waal's inflow in tidal.toml)
# only from late 2025. Before it, the Waal's inflow is Tiel's discharge, 36.9 km
# above Gorinchem against Millingen's 83.4: 12 h later, the region's 27 h
# scaled by the distance (as tidal.toml scales Tiel's lag behind Millingen).
WAAL_BEFORE = {"from": day("2025-11-01"), "site": "tiel.waal", "lag_h": 12}


def network_for(series, start: int, steps: int, cut_km: float | None):
    """The region's network over a window, cut at `cut_km` if given."""
    cfg, built = open_network.load(REGION, NETWORK)
    if start < WAAL_BEFORE["from"]:
        for j in cfg["junctions"]:
            inf = j.get("inflow")
            if isinstance(inf, dict) and inf.get("site") == "millingenaanderijn":
                j["inflow"] = {"source": "rws", "site": WAAL_BEFORE["site"], "lag_h": WAAL_BEFORE["lag_h"]}
            elif isinstance(inf, list):
                j["inflow"] = [
                    {"source": "rws", "site": WAAL_BEFORE["site"], "lag_h": WAAL_BEFORE["lag_h"]}
                    if isinstance(x, dict) and x.get("site") == "millingenaanderijn"
                    else x
                    for x in inf
                ]
    if cut_km is not None:
        cfg, built = split(cfg, built, cut_km)
    saved = open_network.load
    open_network.load = lambda r, n: (cfg, built)  # the driver reads this network
    try:
        d = open_network.drive(REGION, NETWORK, series, start, steps)
    finally:
        open_network.load = saved
    return cfg, built, d


def single(series, start: int, days: float) -> tuple[np.ndarray, dict]:
    """The single-layer network: each scored site's chloride every 10 minutes after the spin-up."""
    cfg, built, d0 = network_for(series, start, 1, None)
    steps = int((days * 86_400 + SPIN_UP_S) / d0.run.dt)
    cfg, built, d = network_for(series, start - SPIN_UP_S, steps, None)
    for site, (lon, lat, _) in SENSORS.items():
        d.stations.setdefault(site, place(built, lon, lat, d.net.channel_ids))
    out = open_network.simulate(d, every=2, salt=cfg["salt"], series=series)
    k = out["times"] >= start
    return out["times"][k].astype(float), {s: out["stations_c"][s][k] for s in SENSORS}


def reduce(d, block: list[str]):
    """The network without the block's channels: renumbered nodes, the gates
    and boundaries still standing. Returns it and the old-to-new node map."""
    keep = [i for i, c in enumerate(d.net.channel_ids) if c not in block]
    used = {d.net.channels[i][0] for i in keep} | {d.net.channels[i][1] for i in keep}
    for g in d.gates:  # a gate joined to the network brings its other side (a level boundary behind sluices)
        if g.from_node in used or g.to_node in used:
            used |= {g.from_node, g.to_node}
    used = sorted(used)
    new = {o: k for k, o in enumerate(used)}
    channels = [(new[c[0]], new[c[1]], *c[2:]) for c in (d.net.channels[i] for i in keep)]
    gates = [open_network.Gate(g.id, new[g.from_node], new[g.to_node], g.cfg, g.devices, g.rule)
             for g in d.gates if g.from_node in new and g.to_node in new]
    gate_keep = [k for k, g in enumerate(d.gates) if g.from_node in new and g.to_node in new]
    stage = [(new[n], s) for n, s in d.run.stage if n in new]
    inflow = [(new[n], s) for n, s in d.run.inflow if n in new]
    # A pool on a junction the network keeps stays with it; one inside the block is left out (#153).
    pool_keep = [k for k, p in enumerate(d.net.pools) if p[1][0][0] in new]
    pools = [(d.net.pools[k][0], [(new[o[0]], *o[1:]) for o in d.net.pools[k][1]], d.net.pools[k][2]) for k in pool_keep]
    z0, chan0, el0 = d.run.initial
    n_pools = len(d.net.pools)
    initial = ([z0[o] for o in used], [chan0[i] for i in keep],
               [el0[k] for k in pool_keep] + [el0[n_pools + k] for k in gate_keep])
    net = Network(len(used), channels, pools, [], [d.net.node_ids[o] for o in used], [d.net.channel_ids[i] for i in keep],
                  [d.net.pool_names[k] for k in pool_keep], [g.id for g in gates])
    run = Run(d.run.t0, d.run.dt, d.run.steps, d.run.theta, stage, inflow, [], initial)
    old_ch = {i: k for k, i in enumerate(keep)}
    stations = {s: (old_ch[c], p) for s, (c, p) in d.stations.items() if c in old_ch}
    stations_x = {s: (old_ch[c], x) for s, (c, x) in d.stations_x.items() if c in old_ch}
    controls = {g: [(old_ch[c], x) for c, x in pts] for g, pts in d.controls.items() if all(c in old_ch for c, _ in pts)}
    disp_fac = [d.dispersion_factor[i] for i in keep] if d.dispersion_factor else []
    return open_network.Driven(
        net=net, run=run, gates=gates, stations=stations, datum=d.datum,
        notes=list(d.notes), series=d.series, intakes={},
        dispersion_factor=disp_fac, stations_x=stations_x, controls=controls,
    ), new


def sea_layers(sensors: dict, t: float, layers: int) -> list[float]:
    """Each layer's salinity at the sea from Hoek van Holland's sensors at time t."""
    cl = [float(np.interp(t, *sensors[dz])) for dz in SEA_SENSORS]
    if layers == 1:
        return [float(to_s(np.mean(cl)))]
    if layers == 2:
        return [float(to_s(0.5 * (cl[0] + cl[1]))), float(to_s(cl[2]))]
    return [float(to_s(c)) for c in cl]


def run_layered(series, sensors: Sensors, wind: Wind, start: int, days: float, layers: int, params: dict,
                cut_km: float | None) -> tuple[np.ndarray, dict, dict]:
    """The block coupled to the rest of the network. Returns the times, each
    scored site's chloride per sensor level, and what the run did."""
    import fdmr_py

    cfg, built, d0 = network_for(series, start, 1, cut_km)
    steps = int((days * 86_400 + SPIN_UP_S) / d0.run.dt)
    cfg, built, d = network_for(series, start - SPIN_UP_S, steps, cut_km)
    sea_index = d.net.node_ids.index(SEA_NODE)
    sea_level = dict(d.run.stage)[sea_index]
    for site, (lon, lat, _) in SENSORS.items():
        d.stations.setdefault(site, place(built, lon, lat, d.net.channel_ids))
    block_ids = block_channels(cut_km)
    d2, new = reduce(d, block_ids)
    nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
    outside = {n for n in nodes_in_block if n == SEA_NODE or d.net.node_ids.index(n) in new}
    carved = layered.carve(built, block_ids, outside, DX, same=SAME, closed=CLOSED)
    port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != SEA_NODE}
    sea_ports = [p for p, n in enumerate(carved.ports) if n == SEA_NODE]
    block = fdmr_py.Layered(carved.cells, carved.faces, len(carved.ports), layers=layers, **params)
    t_start = d.run.t0
    river = float(to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
    z0 = float(d.run.initial[0][0])
    block.set_still(z0, [-1e4] * (layers - 1), [river] * layers)
    salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
    from fdmr_plugins.open_network.salt import Salt

    sv = open_network.solver(d2)
    p0 = points_from(np.array([sv.points()]), d2.net.channels)
    first, pool_at = open_network.element_columns(d2)
    e0 = np.array(sv.elements())
    carry = Salt(d2, salt_cfg, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])
    coupled = layered.Coupled(sv, block, port_nodes, d2.run.dt, layers)
    sea_sensors = sensors.get(SEA_SITE, t_start - 86_400, t_start + steps * int(d.run.dt) + 86_400)
    wt, we, wn = wind.series(t_start, t_start + steps * int(d.run.dt))
    cells = {s: layered.nearest_cell(carved, lon, lat) for s, (lon, lat, _) in SENSORS.items()}
    in_block = {s: cells[s][0] for s in SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
    in_net = {s: d2.stations[s] for s in SENSORS if s not in in_block and s in d2.stations}
    every = 2
    n_rec = steps // every
    times = np.empty(n_rec)
    rec = {s: {dz: np.empty(n_rec) for dz in SENSORS[s][2]} for s in SENSORS}
    node_z = list(d2.run.initial[0])
    levels: dict = {}
    unstable = 0
    sea_prev = z0
    t_cpu = time.process_time()
    far = [-1e4] * (layers - 1)
    for i in range(steps):
        ta, tb = t_start + i * d.run.dt, t_start + (i + 1) * d.run.dt
        params_g = []
        for k, g in enumerate(d2.gates):
            if g.id in d2.controls:  # a gate's salt limit (#195), on the network's salt a step before
                g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
            params_g += [(d2.first_gate + k, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels, g))]
        sea_now = float(sea_level[i])
        sea_b = []
        for _ in sea_ports:
            ia = SEA_INTERFACES[layers] if layers > 1 else []
            sa, sb = sea_layers(sea_sensors, ta, layers), sea_layers(sea_sensors, tb, layers)
            sea_b.append((("level", sea_prev, ia or far, sa), ("level", sea_now, ia or far, sb)))
        sea_prev = sea_now
        node_sal = {p: float(to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}
        w0 = (float(np.interp(ta, wt, we)), float(np.interp(ta, wt, wn)))
        w1 = (float(np.interp(tb, wt, we)), float(np.interp(tb, wt, wn)))
        totals, z_end, unst = coupled.step(params_g, node_z, sea_b, w0, w1, node_sal)
        unstable += unst
        node_z = z_end
        pts = points_from(np.array([sv.points()]), d2.net.channels)
        for s, (c, p) in d2.stations.items():
            levels[s] = float(pts.z[c][0, p])
        extra = []
        for p, nd in port_nodes.items():
            v_in, v_out, s_in, s_out = totals[p]
            q_in, q_out, load = v_out / d.run.dt, v_in / d.run.dt, float(to_cl(s_out)) / d.run.dt
            diff = coupled.taken[p] - (q_in - q_out)  # the water the network took, where it differs
            if diff > 0:
                load += diff * (load / q_in if q_in > 0 else float(to_cl(node_sal[p])))
                q_in += diff
            else:
                q_out -= diff
            extra.append((nd, q_in, load, q_out))
        e = np.array(sv.elements())
        carry.step(i, pts.volume[0], np.array(sv.end_flows()).reshape(-1, 2), [float(e[k]) for k in first], extra,
                   pools=[(float(e[q]), float(e[v])) for q, v in pool_at])
        if (i + 1) % every == 0:
            r = (i + 1) // every - 1
            times[r] = tb
            lv, sal = block.levels(), block.salinities()
            for s, c in in_block.items():
                for dz in SENSORS[s][2]:
                    k = layered.layer_at(lv[c], dz / 100.0)
                    rec[s][dz][r] = float(to_cl(sal[c][k]))
            for s, (c, p) in in_net.items():
                v = carry.at(c, p)
                for dz in SENSORS[s][2]:
                    rec[s][dz][r] = v
    keep = times >= start
    info = {"cpu_s": round(time.process_time() - t_cpu, 1), "steps": steps, "layers": layers, "params": params,
            "cut_km": cut_km, "cells": len(carved.cells), "mean_iterations": round(float(np.mean(coupled.iterations)), 2),
            "unstable_cell_steps": int(unstable), "in_block": sorted(in_block), "in_network": sorted(in_net)}
    return times[keep], {s: {dz: v[keep] for dz, v in by.items()} for s, by in rec.items()}, info


def measures(tm: np.ndarray, m: np.ndarray, tv: np.ndarray, v: np.ndarray) -> dict | None:
    keep = (tv >= tm[0]) & (tv <= tm[-1])
    tv, v = tv[keep], v[keep]
    if len(tv) < 50:
        return None
    mm = np.interp(tv, tm, m)
    err = mm - v
    skill = 1 - np.sum(err**2) / np.sum((np.abs(mm - v.mean()) + np.abs(v - v.mean())) ** 2)
    return {"rmse": round(float(np.sqrt(np.mean(err**2)))), "bias": round(float(err.mean())), "willmott": round(float(skill), 3),
            "median_measured": round(float(np.median(v))), "median_model": round(float(np.median(mm))),
            "p95_measured": round(float(np.percentile(v, 95))), "p95_model": round(float(np.percentile(mm, 95))),
            "readings": int(len(tv))}


def windy_days(wind: Wind, t0: int, t1: int) -> set[int]:
    """The days (since 1970) in the window with the most wind: the top third by mean speed."""
    wt, we, wn = wind.series(t0, t1)
    speed = np.hypot(we, wn)
    days = (wt // 86_400).astype(int)
    means = {dd: float(speed[days == dd].mean()) for dd in np.unique(days) if t0 // 86_400 <= dd < t1 // 86_400}
    cut = np.percentile(list(means.values()), 200 / 3)
    return {dd for dd, s in means.items() if s >= cut}


def score(times: np.ndarray, model: dict, sensors: Sensors, wind: Wind, start: int, days: float, uniform: bool = False) -> dict:
    """Per sensor and per station, all days and windy and calm days apart."""
    t1 = start + int(days * 86_400)
    windy = windy_days(wind, start, t1)
    out = {}
    for site, (_, _, levels) in SENSORS.items():
        meas = {dz: x for dz, x in sensors.get(site, start, t1).items() if len(x[0]) >= 50}  # sensors that read in the window
        st = {"sensors": {}}
        for dz in levels:
            if dz not in meas:
                continue
            tv, v = meas[dz]
            m = model[site] if uniform else model[site][dz]
            dd = (tv // 86_400).astype(int)
            w = np.isin(dd, list(windy))
            st["sensors"][str(dz)] = {"all": measures(times, m, tv, v), "windy": measures(times, m, tv[w], v[w]),
                                      "calm": measures(times, m, tv[~w], v[~w])}
        have = [dz for dz in levels if dz in meas]
        if len(have) > 1:
            top, bot = max(have), min(have)
            tt = meas[top][0]
            vb = np.interp(tt, *meas[bot])
            strat_v = vb - meas[top][1]
            if uniform:
                strat_m = np.zeros(len(tt))
            else:
                strat_m = np.interp(tt, times, model[site][bot]) - np.interp(tt, times, model[site][top])
            st["stratification"] = {"median_measured": round(float(np.median(strat_v))), "median_model": round(float(np.median(strat_m))),
                                    "p95_measured": round(float(np.percentile(strat_v, 95))), "p95_model": round(float(np.percentile(strat_m, 95))),
                                    "rmse": round(float(np.sqrt(np.mean((strat_m - strat_v) ** 2))))}
            mean_v = np.mean([np.interp(tt, *meas[dz]) for dz in have], axis=0)
            mean_m = model[site] if uniform else np.mean([model[site][dz] for dz in have], axis=0)
            st["depth_mean"] = measures(times, mean_m, tt, mean_v)
        out[site] = st
    return out


def summary(sc: dict, sites: list[str]) -> dict:
    """The median over sensors of the RMSE (all, windy, calm) and of Willmott's skill."""
    def med(key, what):
        v = [x[key][what] for s in sites for x in sc[s]["sensors"].values() if x.get(key)]
        return round(float(np.median(v)), 3) if v else None

    return {"median_rmse": med("all", "rmse"), "median_rmse_windy": med("windy", "rmse"), "median_rmse_calm": med("calm", "rmse"),
            "median_willmott": med("all", "willmott"),
            "median_stratification_rmse": (round(float(np.median([sc[s]["stratification"]["rmse"] for s in sites if "stratification" in sc[s]])))
                                           if any("stratification" in sc[s] for s in sites) else None)}


def cut_rule(cache: Path, years: list[int]) -> dict:
    """Per station with sensors at several levels, the share of days on which
    the water is mixed top to bottom: the day's median, over readings taken at
    the same moment at its deepest and shallowest sensors, of deep / shallow
    chloride at most CUT_RATIO. June to October of each year; a day counts
    with at least 72 paired readings (half a day's)."""
    sensors = Sensors(cache)
    out = {}
    for site in CUT_STATIONS:
        per = {}
        for y in years:
            meas = sensors.get(site, day(f"{y}-06-01"), day(f"{y}-11-01"))
            have = sorted(meas)
            if len(have) < 2:
                per[str(y)] = {"days": 0, "note": "fewer than two sensor levels with readings"}
                continue
            top, bot = max(have), min(have)
            tt, vt = meas[top]
            tb, vb = meas[bot]
            common, it, ib = np.intersect1d(tt, tb, return_indices=True)
            ratio = vb[ib] / np.maximum(vt[it], 1.0)
            dd = (common // 86_400).astype(int)
            ratios = [float(np.median(ratio[dd == k])) for k in np.unique(dd) if (dd == k).sum() >= 72]
            per[str(y)] = ({"days": len(ratios), "mixed_share": round(float(np.mean(np.array(ratios) <= CUT_RATIO)), 3),
                            "median_ratio": round(float(np.median(ratios)), 3),
                            "p90_ratio": round(float(np.percentile(ratios, 90)), 3)} if ratios else {"days": 0})
        out[site] = per
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("cut")
    a.add_argument("--years", type=int, nargs="*", default=[2018, 2022])
    a.add_argument("--cache", type=Path, required=True)
    b = sub.add_parser("fit")
    b.add_argument("--train", required=True)
    b.add_argument("--test", required=True)
    b.add_argument("--days", type=float, default=14)
    b.add_argument("--cut-km", type=float, nargs="*", default=[], help="cuts below the Kinderdijk node, km from the sea, scored too")
    b.add_argument("--layers", type=int, nargs="*", default=[2, 3], help="layer counts to fit (1 is run unfitted)")
    b.add_argument("--single", action="store_true", help="also score the single-layer network")
    b.add_argument("--out", type=Path, default=None, help="write here instead of results.json (for runs side by side)")
    b.add_argument("--cache", type=Path, required=True)
    m = sub.add_parser("merge", help="merge side-by-side runs' files into results.json")
    m.add_argument("files", type=Path, nargs="+")
    args = ap.parse_args(argv)
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if args.cmd == "merge":
        exp = old.get("experiment", {"fits": {}, "test_runs": {}})
        for f in args.files:
            x = json.loads(f.read_text(encoding="utf-8"))["experiment"]
            exp.update({k: v for k, v in x.items() if k not in ("fits", "test_runs")})
            exp.setdefault("fits", {}).update(x["fits"])
            exp.setdefault("test_runs", {}).update(x["test_runs"])
        old["experiment"] = exp
        OUT.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
        return 0
    args.cache.mkdir(parents=True, exist_ok=True)
    if args.cmd == "cut":
        old["cut"] = {"rule": f"mixed: the day's median deep/shallow chloride <= {CUT_RATIO}; cut where >= {CUT_DAYS:.0%} of days are mixed",
                      "stations": cut_rule(args.cache, args.years)}
        OUT.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps(old["cut"], indent=1))
        return 0
    out = args.out or OUT
    series = network_check.Series(args.cache / "series.pkl")
    sensors, wind = Sensors(args.cache), Wind(args.cache)
    tr, te = day(args.train), day(args.test)
    block_sites = ["rotterdam.lekhaven", "rotterdam.brienenoordbrug", "spijkenisse.oudemaas.brug", "spijkenisse.beerenplaat"]
    res = {"train": args.train, "test": args.test, "days": args.days, "dx_m": DX, "spin_up_days": SPIN_UP_S / 86_400,
           "fits": {}, "test_runs": {}}

    def save() -> None:
        out.write_text(json.dumps({"experiment": res, "run": datetime.now(timezone.utc).strftime("%Y-%m-%d")}, indent=1) + "\n",
                       encoding="utf-8", newline="\n")

    if args.single:
        t, m = single(series, te, args.days)
        sc = score(t, m, sensors, wind, te, args.days, uniform=True)
        res["test_runs"]["single"] = {"summary": summary(sc, block_sites), "stations": sc}
        print(f"single: {res['test_runs']['single']['summary']}", flush=True)
        save()
    base = {"manning": 0.038, "interfacial": 5e-4, "entrainment": 0.0, "exchange": 0.0, "instability_exchange": 0.0,
            "dispersion": 0.0}
    cuts = [None, *args.cut_km]
    for n in args.layers:
        # Set on the training fortnight at the Kinderdijk cut; the same constants score every cut.
        best = dict(base)
        fits = []
        if n > 1:
            for key, values in GRID.items():
                trial = []
                for v in values:
                    p = dict(best, **{key: v})
                    t, m, info = run_layered(series, sensors, wind, tr, args.days, n, p, None)
                    s = summary(score(t, m, sensors, wind, tr, args.days), block_sites)
                    trial.append((s["median_rmse"], v))
                    fits.append({"params": p, **s, "cpu_s": info["cpu_s"], "mean_iterations": info["mean_iterations"],
                                 "unstable_cell_steps": info["unstable_cell_steps"]})
                    print(f"  train {n} layers {key}={v}: {s}", flush=True)
                    res["fits"][str(n)] = fits
                    save()
                best[key] = min(trial)[1]
        for cut in cuts:
            tag = "kinderdijk" if cut is None else f"cut_{cut:g}km"
            t, m, info = run_layered(series, sensors, wind, te, args.days, n, best, cut)
            sc = score(t, m, sensors, wind, te, args.days)
            res["test_runs"][f"{n}_layers/{tag}"] = {"params": best, "summary": summary(sc, block_sites), "stations": sc, "run": info}
            print(f"{n} layers {tag}: {res['test_runs'][f'{n}_layers/{tag}']['summary']}", flush=True)
            save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
