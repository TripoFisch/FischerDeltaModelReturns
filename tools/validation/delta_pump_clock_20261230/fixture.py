"""Exercise the actual gated hydraulic driver using changing synthetic pump input."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from fdmr_plugins.dsm2 import operate, qual_driver
from fdmr_plugins.transport import state
from test_dsm2_driver import T0, Reader, driver, study


def run(root, theta, case):
    inp = study.__wrapped__(root)
    inp.write_text(inp.read_text().replace("theta 0.6", f"theta {theta}"))
    reader = Reader()
    file = root / "flows.inp"
    spec = "pump pond -1 linear series.dss /A/PUMP/FLOW//15MIN/V1/"

    def pulse(t):
        k = (t - T0) // 300
        if case == "steady":
            return 10.0
        if case == "first":
            return 25.0 if k >= 1 else 2.0
        return [0.0, 10.0, 40.0, 10.0, 0.0, 20.0, 35.0, 5.0][(k // 3) % 8]

    reader.series["/A/PUMP/FLOW//15MIN/V1/"] = (pulse, "CFS", "INST-VAL", 900)
    if case == "opposed":
        spec += "\nreturn pond 1 linear series.dss /A/RETURN/FLOW//15MIN/V1/"
        reader.series["/A/RETURN/FLOW//15MIN/V1/"] = (
            lambda t: 0.4 * pulse(t - 300),
            "CFS",
            "INST-VAL",
            900,
        )
    file.write_text(file.read_text().replace("pump pond -1 last constant 10", spec))
    inputs = driver.read(inp)
    steps = 144
    d = driver.drive(inputs, T0, steps, reader)
    _, _, e, pts = driver.run(d, points=True)
    r = d.run_op
    net = d.net_op
    flows = qual_driver.flows_of(inputs)
    g = qual_driver.solver_grid(
        net, r, qual_driver.dispersion_of(inputs), flows, 500.0, gates=d.specs["gates"]
    )
    flags = qual_driver.qext_pools(g)
    original = r.qext.copy()
    ends = original[:, 2:].sum(axis=1)
    want = theta * ends[1:] + (1.0 - theta) * ends[:-1]
    ix = d.net.pools[0][2]
    applied = next(s for p, k, s in d.run.params if p == 0 and k == ix)
    np.testing.assert_allclose(want, applied, rtol=1.0e-12, atol=1.0e-12)
    assert not pts.flow_parts
    src = qual_driver.Sources(
        {f[0]: np.full(steps + 1, 300.0) for f in flows},
        {g.net.boundary_nodes[0]: np.full(steps + 1, 300.0)},
        [],
    )
    sts = [("c1", 0, 5000.0), ("pond", "pool", 0)]
    for dtype in (np.float32, np.float64):
        w = state.from_solver(
            net, r, e, pts, operate.pool_sizes(net, d.specs), flags, dtype=dtype
        )
        np.testing.assert_array_equal(r.qext, original)
        q = w.qext[1:, 2:].astype(float).sum(axis=1)
        inflow = w.opening_flow[1:].astype(float).sum(axis=1)
        dv = np.diff(w.pool_volume[:, 0].astype(float))
        residual = dv - 300 * (inflow + q)
        _, out, _, check = qual_driver.run(w, src, g, 1, steps, sts, 300.0, every=1)
        row = {
            "case": case,
            "theta": theta,
            "precision": dtype.__name__,
            "peak_rate": float(max(abs(q - want))),
            "v0": float(w.pool_volume[0, 0]),
            "peak_balance": float(max(abs(residual))),
            "initial_error": float(
                abs(
                    w.pool_volume[0, 0]
                    - (w.pool_volume[1, 0].item() - 300 * (inflow[0] + want[0]))
                )
            ),
            "tracer_peak": float(np.max(abs(out - 300.0))),
            "tracer_budget": float(abs(check["unaccounted"]) / check["in"]),
            "right_error": float(max(abs(ends[1:] - want))),
            "equal_error": float(max(abs(0.5 * (ends[1:] + ends[:-1]) - want))),
        }
        yield row


if __name__ == "__main__":
    rows = []
    for theta in (0.6, 0.75, 1.0):
        for case in ("steady", "first", "pulse", "opposed"):
            with TemporaryDirectory() as d:
                rows.extend(run(Path(d), theta, case))
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    for v in rows:
        if v["precision"] == "float64":
            print(
                v["case"],
                v["theta"],
                *(
                    f"{v[k]:.5g}"
                    for k in (
                        "peak_rate",
                        "initial_error",
                        "peak_balance",
                        "tracer_peak",
                        "tracer_budget",
                    )
                ),
            )
