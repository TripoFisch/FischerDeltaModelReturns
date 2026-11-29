"""Our own solver (#118) against DWR's HYDRO on the same Delta, the same days,
the same forcing: read a finished HYDRO run (fdmr_plugins.dsm2.network), run
fdmr_math::saint_venant from HYDRO's state at the window's start, and compare
every channel end's level and flow, the net flow at the gauged channels, and
each pool's level.

With --operate-gates (#120) our solver operates DWR's gates itself, by DWR's
device laws and operating rules on its own water (fdmr_plugins.dsm2.operate),
instead of replaying the flows HYDRO computed through them. It also checks
the laws and rules alone: run on HYDRO's own water, each gate device's flow
against the one HYDRO recorded; and compares each gated channel, and the
Montezuma Slough gates' tidal operation, with HYDRO's.

usage: match_dsm2.py RUN_DIR START_DATE DAYS [--json OUT] [--operate-gates [--dsstool PATH]]
       (RUN_DIR holds output/<modifier>.h5, HYDRO's tidefile)
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import network, operate, output
from fdmr_plugins.dsm2.network import CFS, FT
from fdmr_plugins.fvcom.correct import tidal_mean

# The gauged channels of dsm2.toml's net_checks, with their gauges' names.
GAUGED = {430: "Sacramento R at Rio Vista", 83: "San Joaquin R at Jersey Point", 310: "Threemile Slough",
          274: "Dutch Slough", 106: "Old R at Bacon Island", 144: "Middle R", 90: "Old R near Byron",
          213: "Grant Line Canal", 422: "Sacramento R below Walnut Grove", 423: "Sacramento R below Georgiana Sl"}
DSSTOOL = "/srv/fdmr-data/dsm2/bin/dsstool"  # runner/dsm2/build_dsm2.sh's build on the runner
TIDAL_GATE = ("montezuma_salinity_control", "radial_gates")  # the gate DWR's rules run with the tide


def tidal_op(op: operate.Operated) -> float:
    """The tidal gate's operating fractions, both ways, summed: 0 shut."""
    return sum(op.variables[("gate_op", *TIDAL_GATE, d)].value for d in ("to_node", "from_node"))


def law_check(tf: Path, net: network.Network, run: network.Run, first: int, tool: str) -> tuple[dict, list]:
    """DWR's device laws and rules alone, on HYDRO's own water: run the rules
    on HYDRO's record through the window, and at every step put each
    device's settings and HYDRO's two levels into our law. Against the
    device flow HYDRO recorded: RMS difference over RMS flow, per device;
    and the tidal gate's operation, step by step, as the rules set it there."""
    import h5py

    import fdmr_py

    net2, run2, op, specs = operate.prepare(tf, net, run, first, tool)
    op.sv = operate.solver(net2, run2, specs)
    steps = run.steps
    with h5py.File(tf) as h:
        inp, geo, data = h["hydro/input"], h["hydro/geometry"], h["hydro/data"]
        hydro = data["inst device flow"][first + 1: first + 1 + steps, :, :].astype(float)
        chans = inp["channel"][:]
        ids = [int(c) for c in chans["chan_no"]]
        ends = {c: (int(u), int(d)) for c, u, d in zip(ids, chans["upnode"], chans["downnode"])}
        comp: dict = {}
        for r in geo["hydro_comp_point"][:]:
            comp.setdefault(int(r["channel"]) - 1, []).append((float(r["distance"]), int(r["comp_index"]) - 1))
        res = [network._s(x).lower() for x in geo["reservoir_names"][:]]
        gated = {(int(g.obj), g.node) for g in op.tables.gates if not g.reservoir}

        def end_point(c: int, node: int) -> int:
            pts = sorted(comp[c])
            return pts[-1][1] if ends[ids[c]][1] == node else pts[0][1]

        sides = []
        for g in op.tables.gates:
            body = ("res", res.index(g.obj.lower())) if g.reservoir else ("pt", end_point(ids.index(int(g.obj)), g.node))
            # The node's level: any ungated channel end there (HYDRO holds them at one level).
            other = next(k for k, c in enumerate(ids) if g.node in ends[c] and (c, g.node) not in gated)
            sides.append((body, end_point(other, g.node)))
        pts = sorted({s[1] for s in sides} | {s[0][1] for s in sides if s[0][0] == "pt"})
        lo, hi = pts[0], pts[-1]
        ws = data["inst water surface"][first + 1: first + 1 + steps, lo: hi + 1].astype(float)
        rh = data["reservoir height"][first + 1: first + 1 + steps, :].astype(float)
    ours = np.zeros_like(hydro)
    shape = {g.name: [1 if d.pipe else 0 for d in g.devices] for g in op.tables.gates}
    tidal = []

    def watch(water):
        i = water.k - first - 1
        if i < 0:
            return
        tidal.append(tidal_op(op))
        for gi, g in enumerate(op.tables.gates):
            body, node_pt = sides[gi]
            z1 = rh[i, body[1]] if body[0] == "res" else ws[i, body[1] - lo]
            z2 = ws[i, node_pt - lo]
            s = op.gate_settings(g.name)
            for di, pipe in enumerate(shape[g.name]):
                spec = (pipe, *s[1 + 8 * di: 9 + 8 * di])
                ours[i, di, gi] = fdmr_py.gate_device_flow(spec, z1 * FT, z2 * FT) / CFS

    operate.run_up(op, tf, first + steps, watch)
    out = {}
    for gi, g in enumerate(op.tables.gates):
        for di, d in enumerate(g.devices):
            size = float(np.sqrt(np.mean(hydro[:, di, gi] ** 2)))
            if size > 1.0:
                diff = float(np.sqrt(np.mean((ours[:, di, gi] - hydro[:, di, gi]) ** 2)))
                out[f"{g.name} {d.name}"] = {"hydro_rms_cfs": round(size, 1), "diff_rms_cfs": round(diff, 2),
                                             "share": round(diff / size, 4)}
    return out, tidal


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("start")
    ap.add_argument("days", type=float)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--operate-gates", action="store_true",
                    help="operate DWR's gates by DWR's laws and rules on our own water (#120)")
    ap.add_argument("--dsstool", default=DSSTOOL)
    a = ap.parse_args()
    tf = output.tidefile(a.run_dir)
    import h5py

    with h5py.File(tf) as h:
        d = h["hydro/data/channel flow"]
        from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

        t0, dt = tidefile_start(d.attrs["start_time"][0]), interval_s(d.attrs["interval"][0])
    start = int(datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc).timestamp()) + 8 * 3600
    first = (start - t0) // dt
    steps = int(a.days * 86_400 // dt)
    net, run = network.read(tf, first, steps)
    res: dict = {"days": a.days, "start": a.start, "gates": "operated" if a.operate_gates else "replayed"}
    if a.operate_gates:
        t = time.time()
        res["laws_on_hydro_water"], tidal_hydro = law_check(tf, net, run, first, a.dsstool)
        print(f"laws and rules on HYDRO's own water ({time.time() - t:.0f} s): RMS difference over HYDRO's RMS device flow")
        for k, v in res["laws_on_hydro_water"].items():
            print(f"  {k:50s} {v['share'] * 100:6.2f}% of {v['hydro_rms_cfs']:8.1f} cfs")
        net_op, run_op, op, specs = operate.prepare(tf, net, run, first, a.dsstool)
        op.sv = operate.solver(net_op, run_op, specs)
        operate.run_up(op, tf, first)
        tidal_ours = []
        set_flows = {name: [] for name in op.controlled}

        def watch(i, water):
            tidal_ours.append(tidal_op(op))
            for name, v in set_flows.items():
                v.append(op.variables[("ext_flow", name)].value)

        print(f"network: {net.nodes} nodes, {len(net.channels)} channels, {len(net.pools)} pools, "
              f"{len(specs['gates']) + len(specs['pool_gates'])} gates operated by {len(op.rules.rules)} rules; "
              f"{steps} steps of {dt} s", flush=True)
        t = time.time()
        z, q, e = operate.simulate(op, run_op, specs, first, watch)
        secs = time.time() - t
        sizes = [1 + len(p[1]) + sum(len(s[2]) for s in specs["pool_gates"] if s[0] == k) for k, p in enumerate(net_op.pools)]
        gated = []
        for gr in op.tables.gates:
            if not gr.reservoir:
                gated.append((gr.name, int(gr.obj)))
        ours_op, theirs_op = np.array(tidal_ours), np.array(tidal_hydro)
        res["tidal_gate"] = {"open_share_ours": round(float(np.mean(ours_op > 0)), 3),
                             "open_share_hydro": round(float(np.mean(theirs_op > 0)), 3),
                             "openings_ours": int(np.sum(np.diff((ours_op > 0).astype(int)) == 1)),
                             "openings_hydro": int(np.sum(np.diff((theirs_op > 0).astype(int)) == 1)),
                             "steps_set_differently": int(np.sum(ours_op != theirs_op))}
        # Flows the rules switch (island water use by stage): their means, which a
        # rule that switches every few steps on either model's water can only match on average.
        res["rule_set_flows_mean_cfs"] = {
            name: {"ours": round(float(np.mean(v)), 2),
                   "hydro": round(float(np.mean(op.qext[name][first + 1: first + 1 + steps])), 2),
                   "switches_ours": int(np.sum(np.diff(np.array(v) != 0))),
                   "switches_hydro": int(np.sum(np.diff(op.qext[name][first + 1: first + 1 + steps] != 0)))}
            for name, v in set_flows.items()}
        print("  flows the rules set, mean over the window:", res["rule_set_flows_mean_cfs"])
    else:
        print(f"network: {net.nodes} nodes, {len(net.channels)} channels, {len(net.pools)} pools, {len(net.links)} gates replayed; "
              f"{sum(len(c[4]) for c in net.channels)} points; {steps} steps of {dt} s", flush=True)
        t = time.time()
        z, q, e = network.simulate(net, run, every=1)
        secs = time.time() - t
        sizes = [1 + len(p[1]) for p in net.pools]
        gated = []
    res["seconds"] = round(secs, 1)
    print(f"ran {a.days:g} days in {secs:.1f} s", flush=True)

    tq, tz = run.truth_flow, run.truth_stage  # (steps, channels, 2)
    # Our node levels at each channel end.
    ends = np.array([[c[0], c[1]] for c in net.channels])
    oz = z[:, ends]  # (steps, channels, 2)
    dz = oz - tz
    rms_z = np.sqrt(np.nanmean(dz**2, axis=0))  # (channels, 2)
    dq = q - tq
    rms_q = np.sqrt(np.nanmean(dq**2, axis=0))
    spread = np.nanstd(tq, axis=0)
    rel = rms_q / np.maximum(spread, 1.0)
    per_hour = 3600.0 / dt
    res.update({"level_rms_m": {"median": float(np.median(rms_z)), "p90": float(np.percentile(rms_z, 90)), "max": float(rms_z.max())},
                "flow_rms_over_tidal_spread": {"median": float(np.median(rel)), "p90": float(np.percentile(rel, 90)), "max": float(rel.max())},
                "gauged": {}, "pools": {}, "gated_channels": {}})
    print(f"level, RMS difference over every channel end: median {res['level_rms_m']['median']*100:.1f} cm, "
          f"90th pct {res['level_rms_m']['p90']*100:.1f} cm, max {res['level_rms_m']['max']*100:.1f} cm")
    print(f"flow, RMS difference over the tidal spread: median {res['flow_rms_over_tidal_spread']['median']*100:.1f}%, "
          f"90th pct {res['flow_rms_over_tidal_spread']['p90']*100:.1f}%, max {res['flow_rms_over_tidal_spread']['max']*100:.0f}%")
    worst = np.argsort(rel.max(axis=1))[::-1][:8]
    print("worst channels (flow):", ", ".join(f"{net.channel_ids[k]} ({rel[k].max()*100:.0f}%)" for k in worst))
    worst_z = np.argsort(rms_z.max(axis=1))[::-1][:8]
    print("worst channels (level):", ", ".join(f"{net.channel_ids[k]} ({rms_z[k].max()*100:.1f} cm)" for k in worst_z))
    ids = {c: k for k, c in enumerate(net.channel_ids)}

    def net_flow(x: np.ndarray) -> float:
        return float(np.nanmean(tidal_mean(x, per_hour, edges="missing")))

    for c, name in GAUGED.items():
        k = ids[c]
        ours, theirs = net_flow(q[:, k].mean(axis=1)), net_flow(tq[:, k].mean(axis=1))
        res["gauged"][name] = {"channel": c, "net_ours": round(ours, 1), "net_hydro": round(theirs, 1),
                               "tidal_rel_rms": round(float(rel[k].mean()), 3)}
        print(f"  {name:34s} ch {c:4d}: net {ours:8.1f} against HYDRO {theirs:8.1f} m3/s; tidal flow RMS {rel[k].mean()*100:5.1f}% of its spread")
    for name, c in gated:
        k = ids[c]
        ours, theirs = net_flow(q[:, k].mean(axis=1)), net_flow(tq[:, k].mean(axis=1))
        res["gated_channels"][name] = {"channel": c, "net_ours": round(ours, 1), "net_hydro": round(theirs, 1),
                                       "flow_rms_over_spread": round(float(rel[k].max()), 3),
                                       "level_rms_m": round(float(rms_z[k].max()), 3)}
        print(f"  gate {name:28s} ch {c:4d}: net {ours:8.1f} against HYDRO {theirs:8.1f} m3/s; flow RMS {rel[k].max()*100:5.1f}% "
              f"of its spread; level RMS {rms_z[k].max()*100:.1f} cm")
    if "tidal_gate" in res:
        print("  tidal gate:", res["tidal_gate"])
    off = 0
    for p, (name, size) in enumerate(zip(net.pool_names, sizes)):
        ours = e[:, off]
        off += size + 1  # its unknowns, then the water it holds
        diff = np.sqrt(np.mean((ours - run.truth_pool[:, p]) ** 2))
        res["pools"][name] = round(float(diff), 3)
        print(f"  pool {name:16s} level RMS difference {diff*100:.1f} cm (range {np.ptp(run.truth_pool[:, p])*100:.0f} cm)")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
