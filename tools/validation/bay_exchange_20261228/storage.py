"""Resolve the non-channel share entering Holland Cut at node 102."""

import argparse
import hashlib
import json
from unittest.mock import patch

import numpy as np

from exchange import CASES, HERE, PORTS
from gradient import HOL, inputs
from sources import TARGETS


def capture(case):
    import supply
    from transport_trials import load, qd, receipt, setup, stations, water_check

    inputs()
    state = load(case)
    water, src, grid, issue, last, tr, clock, given, held, *_ = state
    water_check(water, receipt(case))
    setup(case, "river", state, False)
    obs = stations("river", case, grid, given, held)
    obs.append(next(x for x in given if x[0] == HOL))
    net = tr.net
    j = grid.node_ids.index(102)
    assert not net.is_boundary[j] and not any(j in v.bank_node for v in net.basins)
    (opening,) = np.flatnonzero(net.open_node == j)
    pool = net.open_pool[opening]
    assert grid.pool_names[pool] == "franks_tract"
    ledgers = []

    class Audit(supply.Ledger):
        def step(self, w):
            self.sums = np.zeros(8)
            self.q = float(w.opening_flow[opening])
            self.ext = float(w.node_inflow[j]) if w.node_inflow is not None else 0.0
            self.load = float(w.node_load[j]) if w.node_load is not None else 0.0
            count = super().step(w)
            ledgers.append(self.sums)
            return count

        def route(self, rate, flow, total, face, mixed, dt):
            # Observe the current pool before the transport solver advances it.
            entering = max(-self.q, 0) * dt
            returning = max(self.q, 0) * dt
            to117 = max(0, -flow[self.indices[self.dests[0][0]]])
            fraction = to117 / total[j] if total[j] > 1e-9 else 0.0
            feed = max(0, self.ext) * dt
            input_load = self.load * dt if self.ext > 0 else 0
            self.sums += np.array(
                [
                    entering,
                    entering * tr.cp[pool],
                    returning,
                    returning * mixed[j],
                    entering * fraction,
                    entering * tr.cp[pool] * fraction,
                    feed * fraction,
                    input_load * fraction,
                ]
            )
            super().route(rate, flow, total, face, mixed, dt)

    with patch.object(supply, "TARGETS", TARGETS):
        watch = Audit(tr, grid)
        rr, y, _, budget = qd.run(water, src, grid, issue, last, obs, every=3, start=tr)
    water_check(water, receipt(case))
    with (
        np.load(PORTS / (case + "-river.npz")) as old,
        np.load(HERE / (case + "-hol.npz")) as ref,
    ):
        np.testing.assert_array_equal(old["control"], y[:, :-1])
        np.testing.assert_array_equal(ref["hol"], y[:, -1])
        assert abs(budget["unaccounted"]) / budget["mass_start"] == float(
            ref["residual"]
        )
    with np.load(HERE / (case + "-sources.npz")) as archive:
        np.testing.assert_array_equal(watch.log, archive["ports"])
        np.testing.assert_array_equal(watch.totals, archive["totals"])
    np.savez_compressed(HERE / (case + "-storage.npz"), ledger=ledgers, t=clock[rr])


def evaluate(case):
    previous = json.loads((HERE / "sources.json").read_bytes())[case]
    path = HERE / (case + "-storage.npz")
    source = HERE / (case + "-sources.npz")
    assert hashlib.sha256(source.read_bytes()).hexdigest() == previous["sha256"]
    with np.load(path) as f, np.load(source) as old:
        a = f["ledger"]
        np.testing.assert_array_equal(f["t"], old["t"])
        take = old["totals"][:, 0, 2:4]
        ports = old["ports"][:, old["keys"][:, 0] == 102, 4:6].sum(axis=1)
    assert a.shape == (len(take), 8) and np.isfinite(a).all()
    assert np.all(a >= 0)
    error = np.abs(ports + a[:, 4:6] + a[:, 6:8] - take)
    assert (error <= np.maximum(1.0e-5, 1.0e-9 * abs(take))).all(), error.max(axis=0)
    net = a.sum(axis=0)
    seconds = len(a) * 300
    return {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "steps": len(a),
        "max_mismatch": error.max(axis=0).tolist(),
        "from_store_m3s": net[0] / seconds,
        "from_store_ec": net[1] / net[0],
        "back_m3s": net[2] / seconds,
        "back_ec": net[3] / net[2],
        "net_out_m3s": (net[0] - net[2]) / seconds,
        "net_out_load_per_s": (net[1] - net[3]) / seconds,
        "gross_to_117_m3s": net[4] / seconds,
        "external_to_117_m3s": net[6] / seconds,
        "gross_to_117_fraction": net[4] / take[:, 0].sum(),
        "storage_share_of_other_volume": net[4] / (net[4] + net[6]),
        "storage_share_of_other_load": net[5] / (net[5] + net[7]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", choices=CASES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    inputs()
    if args.capture:
        capture(args.capture)
    else:
        results = {case: evaluate(case) for case in CASES}
        dest = HERE / "storage.json"
        if args.check:
            assert results == json.loads(dest.read_bytes())
        else:
            dest.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
        for k, v in results.items():
            print(k, *(round(v[key], 4) for key in list(v)[3:]))
