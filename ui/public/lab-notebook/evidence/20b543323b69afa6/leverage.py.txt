"""Rank reach sensitivity with a transpose solve and verify against direct solutions."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from components import OMEGA
from fdmr_plugins.dsm2.operated_quality import clock_of
from run import observations
from scipy.sparse import csc_matrix, diags
from scipy.sparse.linalg import splu
from transient import G
from water import CASES, SITES, digest

DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
LOCAL = {172, 173, 174, 25, 26, 27, 30}
TYPES = ("resistance", "inertia", "storage")


def inputs(w, x, d):
    ref = CASES[d]
    src = (
        x / "season/09-18" if d == "09-18" else w if d == "11-19" else w / d
    ) / "network.pickle"
    assert digest(src) == ref["water_sha256"]
    with src.open("rb") as f:
        g, h, _, _ = pickle.load(f)
    t = clock_of(g, h)
    ix = np.flatnonzero((t > ref["issue"]) & (t <= ref["last"]) & (t % 900 == 0))
    net = dict(np.load(x / "turnerfork" / (d + ".npz")))
    np.testing.assert_array_equal(t[ix], net["clock"])
    basis = np.exp(1j * OMEGA * np.arange(len(ix)) * 900.0)

    def amplitude(values):
        return 2 * basis.conj() @ (values - values.mean(axis=0)) / len(ix)

    q = amplitude(h.flow[ix].mean(axis=2, dtype=float))
    v = amplitude(h.volume[ix].astype(float))
    np.testing.assert_allclose(q[list(net["codes"]).index(172)], net["q0"], atol=1e-8)
    return net, q, v, basis


def response(net, q, v):
    w = 1j * OMEGA
    n = len(net["boundary"])
    k = len(q)
    u, z = net["start"], net["end"]
    B = csc_matrix(
        (np.r_[np.ones(k), -np.ones(k)], (np.r_[u, z], np.tile(np.arange(k), 2))),
        shape=(n, k),
    )
    l, a = net["length"], net["area"]
    cap = l * net["width"] / 2
    C = abs(B) @ cap
    free = (C > 0) & ~net["boundary"].astype(bool)
    drag = (
        2
        * net["abs_flow"]
        * l
        * net["n"] ** 2
        / (a * a * (a / net["perimeter"]) ** (4 / 3))
    )
    inertia = w * l / (G * a)
    y = 1 / (inertia + drag)
    M = B @ diags(y) @ B.T + diags(w * C)
    solve = splu(M[free][:, free].tocsc()).solve
    f = np.array([-y * drag * q, -y * inertia * q, np.zeros_like(q)])
    draw = np.zeros_like(f)
    draw[2] = w * v / 2
    rows = []
    direct = []
    for code, feet in SITES.values():
        j = list(net["codes"]).index(code)
        r = feet * 0.3048 / l[j]
        row = np.zeros(n, dtype=complex)
        row[u[j]] = y[j] + (1 - r) * w * cap[j]
        row[z[j]] = -y[j] - r * w * cap[j]
        rows.append(row[free])
        raw = np.zeros_like(f)
        raw[:, j] = f[:, j] + (1 - 2 * r) * draw[:, j]
        direct.append(raw)
    rows = np.array(rows)
    raw = np.array(direct)
    lam = solve(rows.T, trans="T")
    D = B[free]
    result = raw - (D.T @ lam).T[:, None, :] * f - (abs(D).T @ lam).T[:, None, :] * draw
    # Verify the complete response operator using direct right-hand sides.
    maximum = 0.0
    for mode in range(3):
        rhs = -(D @ diags(f[mode]) + abs(D) @ diags(draw[mode]))
        exact = rows @ solve(rhs.toarray()) + raw[:, mode]
        maximum = max(maximum, float(abs(result[:, mode] - exact).max()))
    assert maximum < 1e-8
    return result, maximum


def score(w, x, d):
    net, q, v, basis = inputs(w, x, d)
    obs, _ = observations(x, d, net["clock"])
    transfer, err = response(net, q, v)
    gains = {}
    for j, s in enumerate(SITES):
        errors = net[s + "q"] - obs[s, 20]
        ok = np.isfinite(errors)
        if ok.mean() < 0.75:
            continue
        values = errors[ok]
        projection = (values @ basis[ok]) / (values @ values)
        gains[s] = -(projection * transfer[j]).real
    return gains, net["codes"], err


def run(w, x):
    first = [score(w, x, d) for d in DAYS[:3]]
    codes = first[0][1]
    valid = codes >= 0
    assert len(set(codes[valid])) == sum(valid)
    local = np.isin(codes, list(LOCAL))
    initial = np.array([g["TRN"] for g, _, _ in first])
    middle = np.median(initial, axis=0)
    direction = np.sign(middle)
    eligible = ((initial * direction) > 0).all(axis=0) & valid
    ranks = {}
    for i, tag in enumerate(TYPES):
        order = [j for j in np.argsort(-abs(middle[i])) if eligible[i, j]]
        ranks[tag] = order[:5] + [next(j for j in order if local[j])]
    later = [score(w, x, d) for d in DAYS[3:]]
    for _, key, _ in first + later:
        np.testing.assert_array_equal(key, codes)
    report = {
        "n": len(codes),
        "ranked": int(sum(valid)),
        "direct": max(r[2] for r in first + later),
        "sites": [sorted(r[0]) for r in first + later],
        "families": {},
    }
    for i, tag in enumerate(TYPES):
        cases = []
        for j in ranks[tag]:
            sign = int(direction[i, j])
            turns = [float(g["TRN"][i, j] * sign) for g, _, _ in first + later]
            others = [
                {s: float(a[i, j] * sign) for s, a in g.items() if s != "TRN"}
                for g, _, _ in later
            ]
            worst = min(min(row.values()) for row in others)
            good = min(turns[3:]) > 0 and worst >= -0.1
            cases.append(
                {
                    "code": int(codes[j]),
                    "direction": sign,
                    "turner": turns,
                    "other": others,
                    "worst": worst,
                    "qualifies": good,
                }
            )
        report["families"][tag] = cases
    return report


if __name__ == "__main__":
    result = run(Path(sys.argv[1]), Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
