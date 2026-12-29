"""Run additional ground only after verifying that the original water omitted it."""

from datetime import datetime, timezone
import sys, json
from unittest.mock import patch
import numpy as np
import coupled, breach
from coupled import package, operate
from fdmr_plugins import flooded
from fdmr_plugins.flooded import ground
from sherman import SCR, HERE, save
from compiled_pool import NAME


def ledger(state, faces):
    water = state.volume.astype(float)
    assert np.isfinite(water).all() and water.min() >= 0
    flow = state.passed[:, -len(faces) :].astype(float) * faces[None, :]
    assert np.isfinite(flow).all() and not flow[0].any()
    total = water.sum(1)
    net = np.diff(total) - flow[1:].sum(1)
    through = abs(flow).sum()
    return dict(
        start_m3=total[0],
        ending_m3=total[-1],
        bounds=[total.min(), total.max()],
        active=int((water > 0).any(0).sum()),
        wet_faces=int((flow != 0).any(0).sum()),
        gross_m3=through,
        remainder_m3=net.sum(),
        gross_fraction=abs(net).sum() / max(through, 1.0),
        fill_m3=np.maximum(flow, 0).sum(0).tolist(),
        drain_m3=np.maximum(-flow, 0).sum(0).tolist(),
    )


def existing(c, name):
    checks = json.loads((HERE / "walnut-presence.json").read_text())[c]
    assert not checks["compiled"] and NAME in checks["computed"]
    blocks = ground.load(
        package(c) / "region",
        tidal_pools=False,
        on=datetime.fromisoformat(checks["first"]).date(),
    )
    b = dict(blocks)[NAME]
    assert sum(v < 4.0 for _, _, z in b.breaches for v in z) == 8
    assert np.isfinite(np.array(b.bed, float)).sum() == 627
    return NAME, b


def trial(c, arm, creator=existing):
    name, block = creator(c, arm)
    land = flooded.layout(block.spec())
    old = ground.load
    sim = operate.simulate
    transport = breach.qd.run
    record = dict(name=name, arm=arm, n_faces=len(land.bank_sign))

    def include(*args, **kw):
        b = old(*args, **kw)
        assert name not in dict(b)
        return [*b, (name, block)]

    def simulate(op, hyd, specs, first, watch=None, points=False):
        assert watch is None and points
        z, q, e, pts = sim(op, hyd, specs, first, watch=watch, points=points)
        [(node, levels)] = hyd.stage
        np.testing.assert_array_equal(z[:, node], levels)
        info = ledger(pts.blocks[-1], land.bank_sign)
        record["water"] = info
        save(c + "-" + arm + "-lagoon.json", record)
        print(name, info["gross_m3"], info["gross_fraction"], flush=True)
        assert info["gross_m3"] > 0 and info["gross_fraction"] < 1e-6
        return z, q, e, pts

    def score(*args, **kw):
        if len(args) < 6 or not args[5] or "tally" not in kw:
            return transport(*args, **kw)
        old_tally = kw["tally"]

        def tally(j, q, *args):
            a = q.cb[-1]
            assert np.isfinite(a).all() and a.min() >= 0
            record["min_ec"] = float(min(record.get("min_ec", np.inf), a.min()))
            return old_tally(j, q, *args)

        kw["tally"] = tally
        return transport(*args, **kw)

    def edit(net, h, tag):
        assert name not in net.pool_names
        return dict(added=name)

    with (
        patch.object(ground, "load", include),
        patch.object(operate, "simulate", simulate),
        patch.object(breach.qd, "run", score),
    ):
        coupled.run(c, arm, edit)
    assert record["min_ec"] >= 0
    save(c + "-" + arm + "-lagoon.json", record)


if __name__ == "__main__":
    trial(*sys.argv[1:])
