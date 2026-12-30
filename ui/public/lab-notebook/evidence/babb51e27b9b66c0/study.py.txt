"""Paired tracer and hydraulic calculations through the public Python interfaces."""

from pathlib import Path
import json
import sys
import tempfile
from unittest.mock import patch
import numpy as np
import fdmr_py
from fdmr_plugins import flooded, tidal_network as river, transport as tr
from fdmr_plugins.transport import state, reach
from fdmr_plugins.dsm2 import qual_driver


def box(v0, v1, flows, initial, inside=None):
    # Static channel, distinct exterior concentrations at two level boundaries.
    b = tr.Basin(
        len(v0),
        [] if inside is None else [0],
        [] if inside is None else [1],
        [0, len(v0) - 1],
        [0, 1],
    )
    g = tr.Network(2, [0], [1], [300.0], [0.0], boundary_nodes=[0, 1], basins=[b])
    block = tr.Transport(g, np.array([50.0]), basin_volume=[np.array(v0)])
    block.cb[0][:] = initial
    before = block.mass()
    fl = flows if inside is None else [inside, *flows]
    w = tr.Water(
        1.0,
        np.array([50.0]),
        np.array([[0.0, 0.0]]),
        boundary_conc=np.array([1.0, 0.0]),
        basin_volume=[np.array(v1)],
        basin_flow=[np.array(fl)],
    )
    k = block.step(w)
    diff = block.mass() - before - block.inn + block.out
    return dict(
        c=block.cb[0].tolist(), delta=diff, steps=k, enter=block.inn, leave=block.out
    )


def examples():
    results = {}
    for label, v in [
        ("dry", 0.0),
        ("film", 0.001),
        ("part", 0.5),
        ("unit", 1.0),
        ("full", 10.0),
    ]:
        for q in [0.05, 1.0, 5.0]:
            for old in [0.0, 0.35, 1.0]:
                r = box([v], [v + q], [q, 0.0], old)
                r["target"] = (v * old + q) / (v + q)
                results[f"fill-{label}-{q}-{old}"] = r
            results[f"flush-{label}-{q}"] = box([v], [v], [q, -q], 0.3)
            results[f"cross-{label}-{q}"] = box([v, v], [v, v], [q, -q], 0.35, inside=q)
        results[f"idle-{label}"] = box([v], [v], [0.0, 0.0], 0.35)
        results[f"empty-{label}"] = box([v], [0.0], [0.0, -v], 0.35)
    return results


def hydro(shape, dt=300, scheme="semi-implicit", cap=0.0, period=3600):
    sec = ([-4.0, 6.0], [60.0, 60.0], [60.0, 80.0])
    chans = [(k, k + 1, 800.0, 0.028, [sec] * 5) for k in [0, 1]]
    net = river.Network(3, chans, [], [], [100, 101, 102], [1, 2], [], [])
    h = {"deep": 2.0, "dry": -0.03, "thin": 0.005, "bank": -0.02, "closed": -1.0}[shape]
    crest = [0.10, 0.12] if shape == "bank" else []
    b = flooded.Block(
        3,
        2,
        30.0,
        [-h] * 6,
        [0.04] * 6,
        [(1, [(0, flooded.WEST), (3, flooded.WEST)], crest)],
        -121.5,
        38.2,
        [],
    )
    net.flooded.append(b.spec())
    net.flooded_names.append("grid")
    init = ([0.0] * 3, [([0.0] * 5, [0.0] * 5)] * 2, [[0.0]])
    steps = period // dt
    t = dt * np.arange(1, steps + 1)
    levels = [
        (j, (0.24 * np.sin(np.maximum(0.0, t - delay) * 2 * np.pi / period)).tolist())
        for j, delay in [(0, 0), (2, 120)]
    ]
    flow = []
    qx = None
    if cap:
        levels = [(2, [0.0] * steps)]
        q = np.array([0.0, 100.0, 100.0, 0.0] + [0.0] * (steps - 4))
        flow = [(0, q.tolist())]
        qx = np.r_[0.0, q][:, None]
    run = river.Run(1700000000, dt, steps, 0.6, levels, flow, [], init, qext=qx)
    accepted = {}
    native = fdmr_py.SaintVenant

    def instantiate(*args, **kwargs):
        sv = native(*args, **kwargs)
        if cap:
            sv.set_solver_options(cap)

        class Observe:
            index = 0

            def __getattr__(self, key):
                return getattr(sv, key)

            def step(self, *a):
                count = sv.step(*a)
                self.index += 1
                if count > 1:
                    accepted[self.index] = sv.flow_parts()
                return count

        return Observe()

    with patch.object(fdmr_py, "SaintVenant", instantiate):
        _, _, e, pts = river.simulate(
            net, run, every=1, tolerance=1e-10, points=True, flooded_scheme=scheme
        )
    return net, run, e, pts, accepted


def simulate(h, dtype, uniform, parts="driver"):
    net, run, e, pts, accepted = h
    recorded = pts.flow_parts
    if parts != "driver":
        pts.flow_parts = accepted if parts == "all" else {}
    try:
        water = state.from_solver(net, run, e, pts, dtype=dtype)
    finally:
        pts.flow_parts = recorded
    grid = qual_driver.solver_grid(
        net, run, {1: 0.0, 2: 0.0}, [("head", 100, False)] if run.inflow else []
    )
    g = grid.net
    block = tr.Transport(
        g, water.volume[0], conc=float(uniform), basin_volume=[water.basin_volume[0][0]]
    )
    m = block.mass()
    if not uniform:
        block.c[: g.n[0]] = 1.0
        block.cb[0][:] = 0.3
        m = block.mass()
    lo = 1.0
    hi = 0.0
    err = 0.0
    relative = 0.0
    total = 0
    water_error = 0.0
    bank_error = 0.0
    salt = 0.0
    for i in range(1, run.steps + 1):
        q = water.flow[i].astype(float)
        delta = water.volume[i].astype(float) - water.volume[i - 1]
        water_error = max(
            water_error, float(abs(delta - run.dt * (q[:, 0] - q[:, 1])).max())
        )
        fl = water.basin_flow[0][i]
        bank_error = max(
            bank_error,
            abs(float((q[0, 1] - q[1, 0] - fl[-2:].astype(float).sum()) * run.dt)),
        )
        source = np.array([water.qext[i, 0] if run.inflow else 0.0, 0.0, 0.0])
        w = tr.Water(
            run.dt,
            water.volume[i],
            q,
            boundary_conc=np.array([1.0, 1.0, float(uniform)]),
            node_inflow=source,
            node_load=source,
            basin_volume=[water.basin_volume[0][i]],
            basin_flow=[fl],
        )
        total += block.step(w)
        wet = block.vb[0] > 1e-10
        conc = np.r_[block.c, block.cb[0][wet]]
        assert np.isfinite(conc).all()
        lo = min(lo, float(conc.min()))
        hi = max(hi, float(conc.max()))
        diff = abs(block.mass() - m - block.inn + block.out)
        err = max(err, diff)
        relative = max(relative, diff / max(m + block.inn, 1.0))
        salt = max(salt, float(block.cb[0] @ block.vb[0]))
    return dict(
        min=lo,
        max=hi,
        defect=err,
        relative=relative,
        water=water_error,
        bank=bank_error,
        initial=m,
        final=block.mass(),
        enter=block.inn,
        leave=block.out,
        peak_ground=salt,
        steps=total,
        max_steps=block.substeps,
        parts=len(recorded),
        split=len(accepted),
        lengths=sorted(set(a[0] for row in accepted.values() for a in row)),
    )


def audit(output):
    records = {}
    for shape in ("thin", "closed"):
        for cap in (0.0, 0.004, 0.003, 0.002, 0.001):
            try:
                h = hydro(shape, cap=cap)
            except ValueError as exc:
                if "no convergence" not in str(exc):
                    raise
                records[f"{shape}-{cap}-error"] = str(exc)
                continue
            for parts in ("driver", "last", "all"):
                records[f"{shape}-{cap}-{parts}"] = simulate(h, np.float64, True, parts)
    output.write_text(json.dumps(records, indent=2, allow_nan=False) + "\n")


def coupled(output):
    records = {}
    for shape in ("deep", "thin", "dry", "bank"):
        for mode in ("explicit", "semi-implicit"):
            for dt in (300, 60):
                h = hydro(shape, dt, mode)
                for dtype in (np.float64, np.float32):
                    for same in (False, True):
                        records[f"{shape}-{dt}-{mode}-{dtype.__name__}-{int(same)}"] = (
                            simulate(h, dtype, same)
                        )
    output.write_text(json.dumps(records, indent=2, allow_nan=False) + "\n")


def particles(out):
    """Run the published network engine with seeded releases and no decay."""
    records = {}
    for shape in ["deep", "thin", "dry", "bank"]:
        for mode in ["semi-implicit", "explicit"]:
            for dt in (300, 60):
                net, run, e, pts, _ = hydro(shape, dt, mode)
                water = state.from_solver(net, run, e, pts, dtype=np.float64)
                g = qual_driver.solver_grid(net, run, {1: 0.0, 2: 0.0}, [])
                with tempfile.TemporaryDirectory() as root:
                    lay = reach.write(g.net, water, Path(root), g.qext_at, g.qext_pool)
                    for seed in (7, 23, 43):
                        t = water.t0
                        engine = reach.tracer(
                            lay, Path(root), t, seed=seed, dispersion=0.0
                        )
                        engine.set_time(t)
                        for j, x in enumerate([0.995, 0.005]):
                            engine.add_release(j, x, t, 0.5, 1000)
                        counts = []
                        balances = []
                        for delta in range(60, 3601, 60):
                            engine.step_to(t + delta)
                            where, _ = engine.parcels()
                            counts.append(
                                int((np.asarray(where) >= lay.channels).sum())
                            )
                            balances.append(engine.mass_in_water())
                        records[f"{shape}-{mode}-{dt}-{seed}"] = dict(
                            peak=max(counts),
                            last=counts[-1],
                            counts=counts,
                            low=min(balances),
                            high=max(balances),
                        )
    out.write_text(json.dumps(records, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    assert __debug__
    cmd, out = sys.argv[1:]
    if cmd == "box":
        Path(out).write_text(json.dumps(examples(), indent=2, allow_nan=False) + "\n")
    elif cmd == "parts":
        audit(Path(out))
    elif cmd == "river":
        coupled(Path(out))
    elif cmd == "parcels":
        particles(Path(out))
    else:
        raise ValueError(cmd)
