"""Observe the original salt solution without changing donor fluxes or mixing."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
# From the island toward Bacon. The final node is the opposite side of the gauge.
TARGETS = {99: [115], 97: [111], 94: [107, 108], 93: [106], 92: [106]}


class Ledger:
    def __init__(self, tr, g):
        self.tr = tr
        self.original = tr.step
        self.split = tr.split
        self.keys = []
        self.indices = []
        self.nodes = []
        self.map = []
        self.dests = []
        for node, channels in TARGETS.items():
            j = g.node_ids.index(node)
            self.nodes.append(j)
            ports = np.flatnonzero(tr.net.end_node == j)
            destinations = []
            for p in ports:
                ch = int(g.channel_ids[p % len(tr.net.n)])
                if ch in channels:
                    destinations.append(len(self.keys))
                self.keys.append([node, ch])
                self.indices.append(int(p))
                self.map.append(len(self.nodes) - 1)
            assert len(channels) == len(destinations)
            self.dests.append(destinations)
        self.indices = np.array(self.indices)
        self.nodes = np.array(self.nodes)
        self.map = np.array(self.map)
        self.total = np.zeros((len(self.keys), 6))
        self.mixed = np.zeros((len(TARGETS), 4))
        self.log = []
        self.totals = []
        tr.step = self.step

    def step(self, w):
        self.tr.split = self
        self.split0 = self.split
        if self.split0 is not None:
            self.ports = self.split0.ports
            self.cells = self.split0.cells
            assert not set(self.ports).intersection(self.indices)
        assert self.tr.tidal_return is None
        n = self.original(w)
        if self.split0 is not None:
            self.split0.ports = self.ports
        self.tr.split = self.split0
        self.log.append(self.total.copy())
        self.totals.append(self.mixed.copy())
        self.total.fill(0.0)
        self.mixed.fill(0.0)
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        # Positive toward the node. Outgoing water gets the mixed concentration.
        w = total[self.nodes] * dt
        salt = mixed[self.nodes]
        q = flow[self.indices] * dt
        enter = q.clip(min=0)
        load = enter * face[self.indices]
        leave = (-q).clip(min=0)
        take = np.array([leave[a].sum() for a in self.dests])
        frac = np.divide(take, w, out=np.zeros_like(take), where=w > 1.0e-9)
        self.total += np.array(
            [
                enter,
                load,
                leave,
                leave * salt[self.map],
                enter * frac[self.map],
                load * frac[self.map],
            ]
        ).T
        self.mixed += np.array([w, w * salt, take, take * salt]).T
        if self.split0 is not None:
            self.split0.ports = self.ports
            self.split0.route(rate, flow, total, face, mixed, dt)


def capture(case):
    from transport_trials import load, qd, receipt, setup, stations, water_check

    state = load(case)
    water, src, g, issue, last, tr, clock, given, held, *_ = state
    water_check(water, receipt(case))
    setup(case, "river", state, False)
    obs = stations("river", case, g, given, held)
    watch = Ledger(tr, g)
    rr, y, _, check = qd.run(water, src, g, issue, last, obs, every=3, start=tr)
    with np.load(HERE / (case + "-river.npz")) as f:
        np.testing.assert_array_equal(y, f["control"])
    record = json.loads((HERE / "transport.json").read_bytes())[case + "-river"][
        "runs"
    ]["control"]
    residual = abs(check["unaccounted"]) / check["mass_start"]
    assert residual == record["relative_budget"]
    water_check(water, receipt(case))
    np.savez_compressed(
        HERE / (case + "-supply.npz"),
        t=clock[rr],
        keys=np.array(watch.keys),
        totals=np.array(watch.totals),
        ports=np.array(watch.log),
        y=y,
        residual=residual,
    )
    print(case, residual, watch.keys)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "capture":
    capture(sys.argv[2])


def balance(keys, ports, totals):
    result = {}
    for k, node in enumerate(TARGETS):
        index = keys[:, 0] == node
        p = ports[:, index].sum(axis=0)
        full = totals[:, k].sum(0)
        other = full - p[:, [0, 1, 4, 5]].sum(0)
        # The bank/reservoir and outside-water amounts are not named channels.
        assert (other >= -np.maximum(abs(full) * 1.0e-11, 1.0e-5)).all()

        def parts(inflow, mass, outflow, export, routed, dye, full=full):
            return {
                "in_m3": inflow,
                "out_m3": outflow,
                "in_ec": mass / inflow if inflow else None,
                "in_ec_m3": mass,
                "out_ec_m3": export,
                "net_m3": inflow - outflow,
                "net_ec_m3": mass - export,
                "into_target_m3": routed,
                "into_target_ec_m3": dye,
                "fraction": routed / full[2] if full[2] else None,
                "load_share": dye / full[3] if full[3] else None,
                "donor_ec": dye / routed if routed else None,
            }

        result[str(node)] = {
            "targets": TARGETS[node],
            "totals": full.tolist(),
            "other_inputs": other.tolist(),
            "channels": {
                str(j): parts(*row) for j, row in zip(keys[index, 1], p, strict=True)
            },
        }
    return result


def report():
    from check_forks import BASE, CASES

    out = {}
    for case in CASES:
        with np.load(HERE / (case + "-supply.npz")) as f:
            keys = f["keys"]
            port = f["ports"]
            total = f["totals"]
            with np.load(HERE / (case + "-river.npz")) as y:
                np.testing.assert_array_equal(y["control"], f["y"])
                for i, j in [(0, 0), (4, 5)]:
                    np.testing.assert_allclose(
                        port[:, i, :4], y["log_control"][:, j : j + 4], atol=1.0e-6
                    )
            with np.load(BASE / (case + "-river.npz")) as y:
                np.testing.assert_array_equal(y["t"], f["t"])
            rec = json.loads((HERE / "transport.json").read_bytes())[case + "-river"]
            assert float(f["residual"]) == rec["runs"]["control"]["relative_budget"]
        assert port.shape == (len(total), len(keys), 6) and np.isfinite(port).all()
        assert np.isfinite(total).all() and port.min() >= -1.0e-6
        out[case] = {
            "whole": balance(keys, port, total),
            "blocks": [
                balance(keys, port[k : k + 300], total[k : k + 300])
                for k in range(0, len(port), 300)
            ],
        }
    return out


if __name__ == "__main__" and "capture" not in sys.argv:
    from check_forks import write

    write(HERE / "supply.json", report(), "--check" in sys.argv)
