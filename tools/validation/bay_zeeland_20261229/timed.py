"""Clock-identical native-boundary replays on the two-dimensional wave grid."""

import sys

import numpy as np
from barrier import CASES
from zeedata import BOUT, TARGETS, calendar, utc
from zeenetwork import drive

from effective import EFFECTIVE
from pressure import head_law, operator
from trials import suite


def still(d, grid):
    [g] = [g for g in d.gates if g.id == "zandkreeksluis"]
    start = d.run.initial[0][g.from_node]
    assert all(start == g.rule.target_at(t) for t in grid)
    assert not g.rule.faults and not d.run.inflow
    # Starting at a constant target leaves both one-way devices at zero.
    assert g.rule.settings(grid[0], d.run.initial[0], {}, g)[-2:] == [0.0, 0.0]
    return start


def run(period, streams, step, kind, spec):
    dx, cut = spec
    d, ix = drive(
        period, streams, step, EFFECTIVE if kind == "effective" else CASES[kind]
    )
    gate = d.gates[ix]
    t0, score, end = calendar(period)
    t = np.arange(t0 + step, end + 1, step, dtype=np.int64)
    veerse = still(d, t)
    sea = np.asarray(dict(d.run.stage)[gate.to_node])
    assert len(sea) == len(t) and abs(d.run.theta - 0.6) < 1.0e-8
    mat = operator(dx, cut, step)
    fields = mat.fields
    g = fields.grid
    law = head_law(g, kind)
    initial = d.run.initial[0][gate.from_node]
    z = np.full(len(g.storage), initial)
    water = fields.volume(z)
    volume0 = water.sum()
    q = np.zeros(len(g.area))
    inflow = np.zeros(len(g.portals))
    last = np.zeros_like(z)
    readings = np.zeros((len(t), 3))
    ports = np.zeros((len(t), len(inflow)))
    head = np.zeros_like(ports)
    shut = np.zeros(len(t), dtype=bool)
    node_z = d.run.initial[0].copy()
    weights = g.aperture / g.aperture.sum()
    # Retain every sign and mass error. No stage target enters the solve.
    diagnostic = np.empty((len(t), 15))
    for k, o in enumerate(sea):
        node_z[gate.from_node] = float(z[g.portals] @ weights)
        params = gate.rule.settings(float(t[k]), node_z, {BOUT: o}, gate)
        assert (
            params[0] == 1.0 and params[-1] in (0.0, 1.0) and params[-1] == params[-2]
        )
        shut[k] = params[-1] == 0.0
        z, q, inflow, last, water, net, gross, gerr, count = mat.advance(
            z, q, inflow, last, water, o, law, not shut[k]
        )
        ports[k] = inflow
        head[k] = o - z[g.portals]
        node_z[gate.to_node] = float(o)
        readings[k] = z[g.site]
        difference = (fields.wet_volume(z) - water) if cut == 0 else np.zeros(1)
        diagnostic[k] = [
            net,
            gross,
            gerr,
            count,
            water.sum(),
            z.min(),
            z.max(),
            water.min(),
            abs(q / g.area).max(),
            difference[z < 0].sum() if not cut else 0.0,
            difference[z > 0].sum() if not cut else 0.0,
            np.count_nonzero(water < 0.0),
            9810 * mat.dt * np.sum(fields.drag * q * q * g.dx / (9.81 * g.area)),
            abs(inflow / g.aperture).max(),
            z[g.portals] @ weights,
        ]
    assert all(np.isfinite(x).all() for x in (diagnostic, head, ports, readings))
    (
        net,
        gross,
        gerr,
        count,
        volume,
        lowest,
        highest,
        smallest,
        peak,
        missing,
        shelf,
        negative,
        diss,
        gate_speed,
        _inside,
    ) = diagnostic.T
    exterior_q = -ports.sum(axis=1)
    power = head * ports * 9810
    m = t >= score
    # Gate order matches the native sign convention, positive into the sea.
    duration = (t[-1] - t[0]) / (12.4206 * 3600)
    exchange = abs(exterior_q[1:]).sum() * step
    prism = 0.5 * exchange / duration
    residual = (
        volume[-1]
        - volume0
        + step * (exterior_q.sum() - (1.0 - d.run.theta) * exterior_q[-1])
    )
    assert abs(residual - net.sum()) < 0.01 and np.min(power) >= -1.0
    stats = {
        "dx": dx,
        "cut": cut,
        "initial": initial,
        "start": utc(t0),
        "first_score": utc(t[m][0]),
        "last_score": utc(t[-1]),
        "starts": gate.rule.closings,
        "first_closed": utc(t[shut][0]) if shut.any() else None,
        "last_closed": utc(t[shut][-1]) if shut.any() else None,
        "closed_steps": int(shut.sum()),
        "closed_s": int(shut.sum() * step),
        "max_abs_flow_shut_m3s": abs(ports[shut]).max(initial=0.0),
        "max_device_head_residual_m": gerr.max(),
        "max_seaward_m3s": exterior_q[m].max(),
        "max_landward_m3s": -exterior_q[m].min(),
        "integral_absolute_exchange_m3": exchange,
        "mean_prism_m3": prism,
        "mean_scored_prism_m3": 0.5
        * np.sum(abs(exterior_q[m]))
        * step
        / ((end - score + step) / (12.4206 * 3600)),
        "arms_mean_scored_prism_m3": {
            name: abs(ports[m][:, g.arm == k].sum(axis=1)).mean() * 0.5 * 12.4206 * 3600
            for k, name in enumerate(["Roompot", "Schaar", "Hammen"])
        },
        "max_storage_residual_m3": abs(net).max(),
        "max_absolute_local_sum_m3": gross.max(),
        "net_storage_residual_m3": residual,
        "gross_storage_residual_m3": gross.sum(),
        "net_storage_fraction_prism": abs(residual) / prism,
        "net_storage_includes_first_step": True,
        "worst_signed_power_w": power.min(),
        "bed_dissipation_estimate_j": diss.sum(),
        "max_stage_m": highest.max(),
        "min_stage_m": lowest.min(),
        "min_cell_volume_m3": smallest.min(),
        "max_bed_reference_missing_m3": missing.max(),
        "max_wetting_omitted_m3": shelf.max(),
        "n_steps_negative_cell": int((negative > 0.0).sum()),
        "most_negative_cells": int(negative.max()),
        "max_face_speed_ms": peak.max(),
        "max_gate_speed_reference_area_ms": gate_speed.max(),
        "largest_volume_iteration_count": int(count.max()),
        "mean_iterations": count.mean(),
        "veerse_constant_target_m": veerse,
        "veerse_exchange_m3": 0.0,
        "exterior_left_held_hours": max(0, streams[BOUT][0][0] - t0) / 3600,
    }
    return {
        "times": t,
        "stages": dict(zip(TARGETS, readings.T, strict=True)),
        "sea": sea,
        "q": exterior_q,
        "closed": shut,
        "info": stats,
    }


if __name__ == "__main__":
    kind = sys.argv[1]
    types = {"plane": (200, 0), "coast": (200, 3), "depth": (200, 4), "tight": (100, 3)}
    names = (
        ("current", "geometry", "effective")
        if len(sys.argv) < 3
        else tuple(sys.argv[2:])
    )
    assert names and set(names) <= {"current", "geometry", "effective"}
    suite(kind, {kind: types[kind]}, runner=run, gates=names)
