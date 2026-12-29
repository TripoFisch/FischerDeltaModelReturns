"""Isolated radial gate tests exercising the unmodified hydraulic and tracer solvers."""
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import operate
import breach
import fixed_ports

from marsh import MC, HIST, TR, HERE, GATE, RADIAL, clock, package, save, schedule, sha

# Only read a case that was freshly generated, integrity checked by frozen().
def historical(case):
    with chdir(HIST / case):
        return original(case)


original = breach.frozen


def unchanged(net, h, arm):
    # Supply an unchanged legacy observation port required by breach.run().
    p = net.pool_names.index("liberty")
    return dict(mode=arm, ports=[{"column": net.pool_columns[p][0]}])


def run(case, arm):
    issue, end = clock(case)
    tick = time.perf_counter()
    name = case + "-" + arm
    scratch = MC / case
    scratch.mkdir(exist_ok=True)
    sim, transport = operate.simulate, breach.qd.run
    checks = {}
    stages = []
    extra = {}

    def monitor(op, hyd, specs, first, watch=None, points=False):
        assert watch is None and points and op.dt == 300
        times = op.t0 + 300 * np.arange(len(op.ts[RADIAL[0]]))
        ix, x = schedule(case, arm, times, op.ts)
        inp = np.column_stack([op.ts[k][ix] for k in RADIAL])
        changes = np.flatnonzero((x != inp).any(axis=1))
        checks.update(changed=len(changes), first_changed=int(times[ix][changes[0]]) if len(changes) else None)
        for j, k in enumerate(RADIAL):
            op.ts[k][ix] = x[:, j]
        # All earlier settings, warm-up and channel geometry remain identical.
        def see(j, w):
            if w.time <= issue:
                return
            z0, q0 = w.at(512, 7234.0)
            z1, q1 = w.at(513, 0.0)
            zn, qn = w.at(513, 12967.0)
            gate = w.op.gate_settings(GATE)
            stages.append((w.time, z0, z1, zn, q0, q1, qn, *gate[-2:]))
        return sim(op, hyd, specs, first, watch=see, points=points)

    def sample(*args, **kwargs):
        if len(args) < 6 or not args[5] or isinstance(args[0], (str, Path)):
            return transport(*args, **kwargs)
        _, _, g, _, _, obs, *_ = args
        labels = [x[0] for x in obs]
        j = labels.index("Montezuma Slough at Roaring River")
        assert g.channel_ids[obs[j][1]] == 512 and np.isclose(obs[j][2], 7134 * 0.3048)
        point = ("MSL other side", g.channel_ids.index(513), 100 * 0.3048)
        rr, y, tr, budget = transport(*args[:5], [*obs, point], *args[6:], **kwargs)
        extra.update(other=y[:, -1], msl=y[:, j], labels=labels)
        return rr, y[:, :-1], tr, budget

    def review(st, w, y, labels):
        tag = scratch / (name + "-monitor.npz")
        data = np.asarray(stages)
        np.testing.assert_array_equal(data[:, 0], np.arange(issue + 300, end + 1, 300))
        _, _, g, i, last, *_ = st
        flow = w.flow[i + 1:last + 1, [g.channel_ids.index(ch) for ch in (511, 512, 513)]]
        np.savez_compressed(tag, stages=data, flow=flow, **extra)
        checks["monitor_sha256"] = sha(tag)
        checks["gross_to_marsh_m3"] = float(300 * np.maximum(flow[:, 1, 1].astype(float), 0).sum())
        checks["gross_to_river_m3"] = float(300 * np.maximum(-flow[:, 1, 1].astype(float), 0).sum())
        checks["radial_open_steps"] = int((data[:, -2] > 0).sum())
        if arm == "base":
            with np.load(TR / (case + "-margin.npz")) as ref:
                checks["max_control_difference"] = np.max(abs(y - ref["y"]))
                assert checks["max_control_difference"] <= 1e-5
        else:
            # No operation after issue can influence an earlier observation.
            with np.load(MC / (case + "-base.npz")) as ref:
                keep = ref["t"] < (checks["first_changed"] or (end + 1))
                np.testing.assert_allclose(y[keep], ref["y"][keep], rtol=0, atol=1e-8)

    with (chdir(scratch), patch.object(breach, "HERE", MC),
          patch.object(breach, "frozen", historical), patch.object(fixed_ports, "apply", unchanged),
          patch.object(operate, "simulate", monitor), patch.object(breach.qd, "run", sample)):
        breach.run(package(case), case, arm, review)
    checks["elapsed_s"] = time.perf_counter() - tick
    save(name + "-trace.json", checks)
    print(name, checks, flush=True)


if __name__ == "__main__":
    for key in sys.argv[2:]:
        run(sys.argv[1], key)
