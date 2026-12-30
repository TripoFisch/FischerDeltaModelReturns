"""Separate the mouths through channel 30, keeping its total impedance and storage."""

import json
import sys
from pathlib import Path

import numpy as np
from circuit import Response, alternatives, as_pair
from components import OMEGA, components, read, screen
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import spsolve
from score import HERE, scores, stats_for
from water import CASES


def ports(resp, main, alpha, joined=False):
    """Return unit head and discharge responses to east and west outlet injections."""
    n = len(resp.c)
    original = len(resp.y)
    if not 0 < alpha < 1 or resp.start[main] != resp.end[resp.target]:
        raise ValueError("Unattached mouth")
    # Insert a zero-storage junction partway along the existing mainstem.
    # Original storage capacitances remain lumped on the outer ends.
    u = np.r_[resp.start, n]
    v = np.r_[resp.end, resp.end[main]]
    v[main] = n
    cardinality = original + 1
    cols = np.arange(cardinality)
    B = csr_matrix(
        (
            np.r_[np.ones(cardinality), -np.ones(cardinality)],
            (np.r_[u, v], np.r_[cols, cols]),
        ),
        shape=(n + 1, cardinality),
    )
    y = np.r_[resp.y, resp.y[main] / (1 - alpha)]
    y[main] /= alpha
    cap = np.r_[resp.c, 0.0]
    free = np.r_[resp.free & (resp.c > 0), True]
    outlets = np.zeros((n + 1, 2))
    outlets[u[resp.target], :] = 1
    outlets[v[resp.target], 0] = -1
    outlets[v[resp.target] if joined else n, 1] = -1
    K = B @ diags(y) @ B.T + diags(1j * OMEGA * cap)
    h = np.zeros_like(outlets, dtype=complex)
    h[free] = spsolve(K[free][:, free].tocsc(), -outlets[free])
    load = -outlets.T @ h
    if np.linalg.eigvalsh(load.real).min() < -1.0e-11:
        raise ValueError("Negative resistance")
    q = y[:, None] * (B.T @ h)
    continuity = (B @ q + outlets + 1j * OMEGA * cap[:, None] * h)[free]
    if abs(continuity).max() > 1e-9:
        raise ValueError("Flow imbalance")
    assert abs(load[0, 0] - resp.load) < 1e-12
    q[resp.target, :] = 1
    return load, q[:-1], h[:-1], continuity


def drive(resp, parts, circuit, difference):
    load, q, h, balance = circuit
    trunk = complex(*parts["approach"])
    arms = np.array([complex(*v) for v in parts["arms"]])
    # Both paths use the same upstream volume and approach impedance once.
    physical = trunk * np.ones((2, 2)) + np.diag(arms)
    incident = np.array([resp.z0 * resp.q0, resp.z0 * resp.q0 - difference])
    old = np.array([resp.q0, 0])
    branch = np.linalg.solve(physical + load, incident + load @ old)
    change = branch - old
    assert abs(physical @ branch + load @ change - incident).max() < 1e-12
    assert abs((q @ change)[resp.target] - change.sum()) < 1e-9
    assert abs(balance @ change).max() < 1e-8
    return (q @ change, h @ change), {
        "arm_components": [as_pair(v) for v in branch],
        "flow_change": as_pair(change.sum()),
        "max_balance_m3s": abs(balance @ change).max(),
    }


def run(folder, turner, drag):
    geom = json.loads((HERE / "paths.json").read_bytes())
    cases = {}
    for date in CASES:
        x = dict(np.load(folder / (date + ".npz")))
        if drag == "finite":
            x["abs_flow"] = x["effective"]
        raw, _ = read(turner, date)
        obs, _ = screen(raw, x["clock"])
        resp = Response(x)
        main = list(x["codes"]).index(30)
        base = scores(x, resp, obs, resp.z0, "network")
        variants = {}
        for key, row in geom.items():
            alpha = row["west_fraction_30"]
            z = x["main_stages"]
            f = alpha * (z.shape[1] - 1)
            j = int(f)
            west = z[:, j] + (f - j) * (z[:, j + 1] - z[:, j])
            (dh,) = components([west - x["east_head"]])
            impedance, parts = alternatives(
                resp.site, row["paths"], resp.site.roughness, 0.0, "fork"
            )
            joined = ports(resp, main, alpha, True)
            (q, h), _ = drive(resp, parts, joined, 0.0)
            baseline = resp.apply(impedance, "network")
            np.testing.assert_allclose(h, baseline[1], atol=1.0e-10)
            np.testing.assert_allclose(q, baseline[0], atol=1.0e-8)
            external = ports(resp, main, alpha)
            for name, difference in (("equal", 0.0), ("gradient", dh)):
                correction, diagnostic = drive(resp, parts, external, difference)
                result = scores(x, resp, obs, impedance, "network", correction)
                variants[key + "_" + name] = {
                    "diagnostic": diagnostic,
                    "west_minus_east_m": as_pair(dh),
                    "max_east_disagreement_m": max(abs(z[:, 0] - x["east_head"])),
                    "network": result,
                }
        cases[date] = {"baseline": base, "variants": variants}
    return cases


def summarize(cases):
    summary = {}
    for k in next(iter(cases.values()))["variants"]:
        results = {}
        for site in next(iter(cases.values()))["baseline"]:
            stats = {}
            for kind in ("flow", "stage"):
                pairs = [
                    (r["baseline"][site][kind], r["variants"][k]["network"][site][kind])
                    for r in cases.values()
                    if "mae" in r["baseline"][site][kind]
                ]
                if pairs:
                    stats[kind] = stats_for(pairs, kind)
            results[site] = stats
        summary[k] = results
    return summary


if __name__ == "__main__":
    folder, turner, out = map(Path, sys.argv[1:4])
    for drag in ("tangent", "finite"):
        cases = run(folder, turner, drag)
        summary = summarize(cases)
        dest = out if drag == "tangent" else out / "finite"
        (dest / "ports.json").write_text(
            json.dumps(
                {"cases": cases, "summary": summary},
                separators=(",", ":"),
                allow_nan=False,
            )
            + "\n"
        )
        for k, row in summary.items():
            flow = row["TRN"]["flow"]
            print(
                drag,
                k,
                *[
                    round(flow[x]["new_median"], 2)
                    for x in ("delay_min", "amplitude", "complex_error", "mae", "rmse")
                ],
                flow["joint_phase_complex"],
                flow["turns"],
                flow["passes"],
            )
