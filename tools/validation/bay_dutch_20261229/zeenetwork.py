"""Use the full hydraulically connected Eastern Scheldt graph in isolation."""

from unittest.mock import patch

import fdmr_py
import numpy as np
from fdmr_plugins import open_network as native

from barrier import Parallel
from zeedata import BOUT, GATE, REGION, TARGETS, calendar, utc


def component(step):
    cfg, built = native.load(REGION, "tidal")
    assert cfg["network"]["datum"] == "NAP"
    allnodes = {"os-roompot"}
    edges = cfg["channels"] + cfg["gates"]
    while True:
        added = {
            v
            for x in edges
            if {x["from"], x["to"]} & allnodes
            for v in (x["from"], x["to"])
        }
        if not added - allnodes:
            break
        allnodes.update(added)
    assert len(allnodes) == 7
    cfg["junctions"] = [j for j in cfg["junctions"] if j["id"] in allnodes]
    for key in ("channels", "gates"):
        cfg[key] = [c for c in cfg[key] if c["from"] in allnodes]
        assert all(c["to"] in allnodes for c in cfg[key])
    for obj in (cfg, built):
        obj["pools"] = [p for p in obj["pools"] if p["junction"] in allnodes]
        assert len(obj["pools"]) == 3
    built["junctions"] = {k: v for k, v in built["junctions"].items() if k in allnodes}
    built["channels"] = [c for c in built["channels"] if c["from"] in allnodes]
    assert all((c["from"] in allnodes) == (c["to"] in allnodes) for c in edges)
    assert {c["id"] for c in cfg["channels"]} == {c["id"] for c in built["channels"]}
    assert len(built["channels"]) == 4 and len(cfg["gates"]) == 2
    assert {g["id"] for g in cfg["gates"]} == {GATE, "zandkreeksluis"}
    cfg["stations"] = [s for s in cfg["stations"] if s["site"] in TARGETS]
    cfg["intakes"] = []
    cfg.pop("salt")
    cfg["network"]["dt_s"] = step
    assert all("inflow" not in j and "diversion" not in j for j in cfg["junctions"])
    assert [j["stage"]["site"] for j in cfg["junctions"] if "stage" in j] == [BOUT]
    return cfg, built


def inventory():
    cfg, b = component(300)
    sites = []
    for s in cfg["stations"]:
        k, p = native.place(b["channels"], s)
        c = b["channels"][k]
        sites.append(
            {
                "station": s,
                "channel": c["id"],
                "section": p,
                "section_coordinate": c["coords"][p]
                if len(c["coords"]) == len(c["sections"])
                else None,
                "section_m": c["sections"][p]["at_m"],
                "projected_m": native.place_along(b["channels"], s)[1],
            }
        )
    return {
        **cfg,
        "projected": sites,
        "built_channels": [
            {k: c[k] for k in ("id", "length_m", "unsurveyed_m")} for c in b["channels"]
        ],
    }


def drive(period, streams, step, opening, mutate=None):
    cfg, b = component(step)
    start, _score, end = calendar(period)
    if mutate is not None:
        mutate(cfg, b)
    [g] = [g for g in cfg["gates"] if g["id"] == GATE]
    if opening:
        opening.configure(g)
    t, z, _ = streams[BOUT]
    requested = []

    def boundary(src, site, q, t0, t1):
        assert (src, site, q) == ("rws", BOUT, "water_level")
        assert t0 <= start and t1 >= end and t[-1] >= end
        grid = np.arange(start, end + step, step, dtype=np.int64)
        if period != "ordinary":
            assert grid[0] >= t[0]
        requested.append(site)
        return list(zip(grid, np.interp(grid, t, z), strict=True))

    with patch.object(native, "load", return_value=(cfg, b)):
        d = native.drive(REGION, "tidal", boundary, start, (end - start) // step)
    assert requested == [BOUT] and set(d.stations) == set(TARGETS)
    assert set(d.gate_stages) == {BOUT} and not d.run.inflow
    [idx] = [i for i, g in enumerate(d.gates) if g.id == GATE]
    gate = d.gates[idx]
    assert gate.cfg["from"] == "os-roompot" and gate.cfg["to"] == "os-roompot-buiten"
    assert d.gate_stages[BOUT] == gate.to_node
    if opening and opening.head:
        gate.rule = Parallel(gate.rule, opening)
    return d, idx


def run(period, streams, step, opening, mutate=None):
    d, ix = drive(period, streams, step, opening, mutate)
    gate = d.gates[ix]
    sim = native.simulate(d, channels=True)
    # Compute diagnostics independent of the observed interior stages.
    t = sim["times"].astype(np.int64)
    assert np.all(np.diff(t) == step)
    param = np.asarray(sim["gates"][GATE])
    seal = param[:, -1] == 0.0
    assert np.all((param[:, 0] == 1.0) & (param[:, -2] == param[:, -1]))
    q = sim["gate_q"][:, ix]
    i, o = sim["node_z"][:, gate.from_node], sim["node_z"][:, gate.to_node]
    assert np.allclose(o, dict(d.run.stage)[gate.to_node], atol=1e-6, rtol=0.0)
    head = i - o
    predicted = np.array(
        [
            fdmr_py.gate_device_flow((0, *p[1:]), a, b)
            for p, a, b in zip(param, i, o, strict=True)
        ]
    )
    [room] = [k for k, c in enumerate(d.net.channels) if c[0] == gate.from_node]
    balance = q + sim["end_q"][:, room, 0]
    lengths = [c[2] for c in d.net.channels]
    volume = sim["ch_area"] @ lengths + sim["pool_vol"].sum(axis=1)
    assert all(
        np.isfinite(v).all()
        for v in (
            sim["node_z"],
            sim["end_q"],
            sim["gate_q"],
            volume,
            sim["pool_q"],
            predicted,
        )
    )
    theta = d.run.theta
    residual = np.diff(volume) + step * (theta * q[1:] + (1.0 - theta) * q[:-1])
    area = np.sum(np.abs(q[1:])) * step
    _, score, end = calendar(period)
    m = t >= score
    normal = (t[-1] - t[0]) / (12.4206 * 3600)
    half_mean = 0.5 * area / normal
    info = {
        "initial": d.run.initial[0],
        "start": utc(t[0] - step),
        "first_score": utc(t[m][0]),
        "last_score": utc(t[-1]),
        "starts": gate.rule.closings,
        "first_closed": utc(t[seal][0]) if seal.any() else None,
        "last_closed": utc(t[seal][-1]) if seal.any() else None,
        "closed_steps": int(seal.sum()),
        "closed_s": int(seal.sum() * step),
        "max_abs_flow_shut_m3s": abs(q[seal]).max(initial=0.0),
        "max_roompot_kirchhoff_error_m3s": abs(balance).max(),
        "max_device_residual_m3s": abs(q - predicted).max(),
        "device_rms_residual_m3s": np.sqrt(np.mean((q - predicted) ** 2)),
        "max_seaward_m3s": q[m].max(),
        "max_landward_m3s": -q[m].min(),
        "integral_absolute_exchange_m3": area,
        "volume_state_excludes_initial_sample": True,
        "mean_prism_m3": half_mean,
        "mean_scored_prism_m3": 0.5
        * np.sum(abs(q[m]))
        * step
        / ((end - score + step) / (12.4206 * 3600)),
        "max_storage_residual_m3": abs(residual).max(),
        "net_storage_residual_m3": residual.sum(),
        "gross_storage_residual_m3": abs(residual).sum(),
        "net_storage_fraction_prism": abs(residual.sum()) / half_mean,
        "worst_signed_power_w": np.min(1000 * 9.81 * q * head),
        "active_work_count_below_minus_1w": int((1000 * 9.81 * q * head < -1.0).sum()),
        "max_stage_m": sim["node_z"].max(),
        "min_stage_m": sim["node_z"].min(),
        "exterior_left_held_hours": max(0, streams[BOUT][0][0] - (t[0] - step)) / 3600,
    }
    return {
        "times": t,
        "stages": sim["stations"],
        "sea": o,
        "q": q,
        "closed": seal,
        "info": info,
    }
