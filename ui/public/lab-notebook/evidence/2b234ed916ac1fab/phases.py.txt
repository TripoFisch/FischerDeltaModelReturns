"""Move staggered releases through exactly the synthetic flood wave used for tracer balances."""

import json
from pathlib import Path
import sys
import tempfile

import numpy as np
import fdmr_py
from fdmr_plugins.transport import reach, state
from fdmr_plugins.dsm2 import qual_driver
from study import hydro


def run():
    out = []
    for shape in ["deep", "thin", "dry", "bank", "closed"]:
        for mode in ["semi-implicit", "explicit"]:
            for dt in (300, 60):
                net, run, e, pts, _ = hydro(shape, dt, mode)
                water = state.from_solver(net, run, e, pts, dtype=np.float64)
                g = qual_driver.solver_grid(net, run, {1: 0.0, 2: 0.0}, [])
                times = np.arange(run.steps + 1) * dt
                bank = water.basin_flow[0][:, -2:]
                vol = water.basin_volume[0]
                with tempfile.TemporaryDirectory() as root:
                    lay = reach.write(g.net, water, Path(root), g.qext_at, g.qext_pool)
                    for lag in [0, 300, 600, 900, 1200, 1800]:
                        for seed in [7, 23, 43]:
                            engine = reach.tracer(
                                lay, Path(root), water.t0, seed=seed, dispersion=0.0
                            )
                            t = water.t0 + lag
                            engine.set_time(t)
                            for channel, x in enumerate([0.995, 0.005]):
                                engine.add_release(channel, x, t, 0.5, 1000)
                            counts = []
                            mass = []
                            empty = []
                            for sec in range(lag + 60, 3601, 60):
                                engine.step_to(water.t0 + sec)
                                where, _ = engine.parcels()
                                where = np.asarray(where, dtype=int)
                                pool = where[where >= lay.channels] - lay.channels
                                counts.append(len(pool))
                                row = sec // dt
                                a = (sec % dt) / dt
                                v = (1.0 - a) * vol[row] + a * vol[
                                    min(row + 1, run.steps)
                                ]
                                empty.append(int((v[pool] <= 1e-9).sum()))
                                mass.append(engine.mass_in_water())
                            out.append(
                                dict(
                                    bed=shape,
                                    mode=mode,
                                    dt=dt,
                                    lag=lag,
                                    seed=seed,
                                    water_in_m3=float(
                                        np.maximum(0.0, bank[times > lag]).sum() * dt
                                    ),
                                    high=max(counts),
                                    last=counts[-1],
                                    parcel_minutes=sum(counts),
                                    empty_minutes=sum(empty),
                                    dry_at_end=empty[-1],
                                    mass_min=min(mass),
                                    mass_max=max(mass),
                                )
                            )
    return out


if __name__ == "__main__":
    print(fdmr_py.__file__)
    rows = run()
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    for shape in ["deep", "thin", "dry", "bank", "closed"]:
        a = [r for r in rows if r["bed"] == shape]
        print(
            shape,
            len(a),
            sum(v["high"] > 0 for v in a),
            max(v["high"] for v in a),
            sum(v["empty_minutes"] for v in a),
            sum(v["dry_at_end"] for v in a),
            round(max(v["water_in_m3"] for v in a), 2),
        )
