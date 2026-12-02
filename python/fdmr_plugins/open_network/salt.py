"""Chloride (or any dissolved substance) on an open-data network's own water
(#23): the transport block (`fdmr_plugins.transport`, #124) handed, step by
step, what our solver computed: each channel's water and its end flows over
the step, the rivers' inflows, and what passes each gate.

- **Channels** are cut into cells of about `cell_m`; each has one dispersion
  length `dispersion_m` (lambda, the exchange flow lambda |Q| / dx between
  neighbouring cells, as QUAL's; ref:dsm2), times a channel's own factor
  where the region gives one (#178, `fdmr_plugins.carve`).
- **Level boundaries** (the sea) bring in water at the concentration
  measured there (`boundary`: station per junction); water leaving there
  carries the node's mix.
- **Rivers** bring in water at a concentration (`rivers`: a station's
  measured series, or a fixed value with its source).
- **Gates** join two junctions with no channel between: what passes one is a
  flow out of one node and into the other, carrying the mix of the node it
  left as that node stood a step before (a gate onto a level boundary brings
  in the boundary's water).
- **Pools** (#153) are the transport block's well-mixed pools, each with
  one opening onto its junction.
- **The start**: every cell and pool at the river's concentration; the
  run's first days settle it (`spin_up`) and are not judged.
"""

from __future__ import annotations

import numpy as np

from fdmr_plugins import transport


class Salt:
    def __init__(self, d, cfg: dict, series, volumes: np.ndarray, pool_volumes=None, pool_flows=None):
        net = d.net
        self.d, self.cfg = d, cfg
        up = [c[0] for c in net.channels]
        down = [c[1] for c in net.channels]
        length = [c[2] for c in net.channels]
        stage_nodes = [n for n, _ in d.run.stage]
        factor = list(getattr(d, "dispersion_factor", None) or [1.0] * len(up))  # a channel's own (#178)
        self.tn = transport.Network(net.nodes, up, down, length, [cfg["dispersion_m"] * f for f in factor],
                                    pools=len(net.pools), openings=[(k, p[1][0][0]) for k, p in enumerate(net.pools)],
                                    boundary_nodes=stage_nodes, cell_length=cfg.get("cell_m", 500.0))
        times = d.run.t0 + d.run.dt * np.arange(d.run.steps + 1)
        from . import on_steps

        node = {j: k for k, j in enumerate(net.node_ids)}
        self.bc = np.zeros(net.nodes)
        self.boundary = {}
        for j, src in cfg["boundary"].items():
            rows = series(src["source"], src["site"], "chloride", int(times[0]) - 86_400, int(times[-1]) + 3600)
            if rows and rows[-1][0] < times[-1]:  # past the last reading (a forecast run): held, and said
                from . import stamp

                note = f"{src['site']} chloride: held at its last value ({rows[-1][1]:.0f} mg/L) after {stamp(rows[-1][0])}"
                if note not in d.notes:
                    d.notes.append(note)
                rows = [*rows, *((t, rows[-1][1]) for t in range(rows[-1][0] + 3600, int(times[-1]) + 3600, 3600))]
            self.boundary[node[j]] = on_steps(times, rows, f"{src['site']} chloride", max_gap_s=24 * 3600)
        self.river_c = {}
        for j, src in cfg["rivers"].items():
            if "value" in src:
                self.river_c[node[j]] = np.full(len(times), float(src["value"]))
            else:
                rows = series(src["source"], src["site"], "chloride", int(times[0]) - 86_400, int(times[-1]) + 3600)
                self.river_c[node[j]] = on_steps(times, rows, f"{src['site']} chloride", max_gap_s=48 * 3600)
        c0 = float(np.mean([v[0] for v in self.river_c.values()])) if self.river_c else 0.0
        if pool_volumes is None:  # its area times its water's depth at the start
            z0 = d.run.initial[0]
            pool_volumes = [p[0][1][0] * max(z0[p[1][0][0]] - p[0][0][0], 0.0) for p in net.pools]
        self.tr = transport.Transport(self.tn, volumes, pool_volume=np.asarray(pool_volumes, dtype=float), conc=c0)
        # Each opening's flow a step before, the step's mean weighted as the scheme weights it (at rest to start).
        self.pool_q_prev = np.zeros(len(net.pools)) if pool_flows is None else np.asarray(pool_flows, dtype=float)
        self.inflow = {n: np.asarray(s) for n, s in d.run.inflow}
        self.q_prev = None
        self.k = 0

    def step(self, i: int, volumes: np.ndarray, q_end: np.ndarray, gate_q: list[float], extra=(), pools=()) -> None:
        """Carry the substance over step i on its water: the channels' volumes
        at the step's end, their end flows now (the step's mean is taken as
        the scheme weights them), each gate's flow from -> to. `extra` adds
        flows at nodes from a block joined there (#179), each (node, flow in,
        its load, flow out): what comes in carries its own load, what goes
        out the node's water, as separate terms. `pools`: each pool's
        opening flow into it and the water it holds at the step's end."""
        d, theta = self.d, self.d.run.theta
        q_mean = q_end if self.q_prev is None else theta * q_end + (1 - theta) * self.q_prev
        self.q_prev = q_end
        n = d.net.nodes
        inflow, load = np.zeros(n), np.zeros(n)
        for nd, s in self.inflow.items():
            inflow[nd] += s[i]
            load[nd] += s[i] * self.river_c.get(nd, np.zeros(i + 2))[i + 1]
        bc = self.bc
        for nd, s in self.boundary.items():
            bc[nd] = s[i + 1]
        for g, q in zip(d.gates, gate_q):
            a, b = g.from_node, g.to_node
            src, dst = (a, b) if q >= 0 else (b, a)
            qq = abs(q)
            conc = bc[src] if src in self.boundary else self.tr.cn[src]
            if src not in self.boundary:
                inflow[src] -= qq
            if dst not in self.boundary:
                inflow[dst] += qq
                load[dst] += qq * conc
        outflow = None
        for nd, q_in, q_load, q_out in extra:
            if outflow is None:
                outflow = np.zeros(n)
            inflow[nd] += q_in
            load[nd] += q_load
            outflow[nd] += q_out
        pool_kw = {}
        if len(pools):
            q_open = np.array([q for q, _ in pools])
            q_open_mean = theta * q_open + (1 - theta) * self.pool_q_prev
            self.pool_q_prev = q_open
            pool_kw = {"pool_volume": np.array([v for _, v in pools]), "opening_flow": q_open_mean}
        w = transport.Water(dt=d.run.dt, volume=volumes, q_end=q_mean, node_inflow=inflow, node_load=load,
                            node_outflow=outflow, boundary_conc=bc.copy(), **pool_kw)
        self.tr.step(w)
        self.k += 1

    def at(self, channel: int, point: int) -> float:
        m = len(self.d.net.channels[channel][4])
        x = self.d.net.channels[channel][2] * point / (m - 1)
        return self.tr.at(channel, x)
