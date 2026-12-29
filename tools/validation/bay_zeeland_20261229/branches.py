"""Native Saint-Venant runs. Keep all original outlet components connected."""

from functools import lru_cache

import fdmr_py
import numpy as np
from barrier import CASES
from fdmr_plugins import open_network as native
from zeedata import BOUT, GATE, calendar, utc
from zeenetwork import drive

from corridors import A
from effective import EFFECTIVE
from profiled import CUTS, build, curves, install
from trials import suite


@lru_cache(maxsize=16)
def scenario(name, cut, spacing):
    return build(name, cut, spacing)


def further(d, sim, rooms, m, volume, normal, step):
    pz = sim["pool_z"][:, 1:]
    pq = sim["pool_q"][:, 1:]
    nodes = [spec[1][0][0] for spec in d.net.pools[1:]]
    pool_head = sim["node_z"][:, nodes] - pz
    passive = pool_head * pq * 9810
    gross = np.sum(abs(pq), axis=0) * step
    bins = {}
    for j, name in enumerate(d.net.pool_names[1:]):
        bins[name] = {
            "max_head_m": abs(pool_head[:, j]).max(),
            "rms_head_m": np.sqrt((pool_head[:, j] ** 2).mean()),
            "max_absolute_q_m3_s": abs(pq[:, j]).max(),
            "minimum_power_w": passive[:, j].min(),
            "gross_m3": gross[j],
        }
    z = sim["gate_q"][:, d.net.gate_names.index("zandkreeksluis")]
    heads = {}
    for j in rooms:
        x = sim["end_q"][m, j, 0]
        heads[d.net.channel_ids[j]] = {
            "max_in_m3s": x.max(),
            "max_out_m3s": -x.min(),
            "mean_prism_m3": 0.5 * abs(x).mean() * 12.4206 * 3600,
        }
    return {
        "links": bins,
        "inlet_sections": heads,
        "pool_worst_signed_power_w": passive.min(initial=0.0),
        "min_pool_volume_m3": sim["pool_vol"].min(),
        "min_channel_average_section_m2": sim["ch_area"].min(),
        "min_system_water_m3": volume.min(),
        "veerse_peak_absolute_exchange_m3s": abs(z).max(),
        "veerse_gross_m3": abs(z).sum() * step,
        "veerse_net_m3": z.sum() * step,
        "veerse_mean_prism_m3": abs(z).sum() * step / normal * 0.5,
    }


def run(period, streams, step, which, spec):
    name, cut, factor, spacing = spec
    channels, pools = scenario(name, cut, spacing)

    def mutation(cfg, b):
        install(cfg, b, channels, pools)

    opening = EFFECTIVE if which == "effective" else CASES[which]
    d, ix = drive(period, streams, step, opening, mutation)
    curves(d, pools, factor)
    assert all(abs(c[3] - 0.026) < 1.0e-12 for c in d.net.channels)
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
    assert all(c[1] != gate.from_node for c in d.net.channels)
    rooms = [k for k, c in enumerate(d.net.channels) if c[0] == gate.from_node]
    balance = q + sim["end_q"][:, rooms, 0].sum(axis=1)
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
    info.update(further(d, sim, rooms, m, volume, normal, step))
    return {
        "times": t,
        "stages": sim["stations"],
        "sea": o,
        "q": q,
        "closed": seal,
        "info": info,
    }


def tests(name, spacing):
    return {
        f"{name}{cut}{'free' if factor == 10 else 'finite' if cut else 'full'}": (
            name,
            cut,
            factor,
            spacing,
        )
        for cut in CUTS
        for factor in ((1, 10) if cut else (1,))
    }


if __name__ == "__main__":
    for name in A["layouts"]:
        suite(
            name,
            tests(name, 1500),
            runner=run,
            gates=("current", "geometry", "effective"),
        )
