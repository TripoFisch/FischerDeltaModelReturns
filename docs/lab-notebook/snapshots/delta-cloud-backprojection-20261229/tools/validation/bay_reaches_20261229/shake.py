"""Earlier state inversion with common instrument offsets, finite memory and scale.

The reference matrix-free fit is checked against an explicit restricted transport
map. Samples are rows of the map from the PREVIOUS 25 h, never of future water.
"""

from admit import observations, pack, NT, DT, carry_run
from regional import SCR
import sys, time
import numpy as np
from scipy.sparse import eye, vstack, diags, csr_matrix
from scipy.sparse.linalg import LinearOperator, cg
from scipy.linalg import eigvalsh
from scipy.sparse.csgraph import structural_rank
from renew import transport, blank

from regional import design


def make(c, st, o, which):
    if which:
        y = st[-1]
        _, _, valid, _, bound = design(st, c)
        keep = valid.any(0)
        scale, lag = dict(
            up=(1.03, 0), down=(0.97, 0), early=(1.0, -3), late=(1.0, 3), cell=(1.0, 0)
        )[which]
        v = np.roll(y[:, keep], lag, axis=0) * scale
        if lag > 0:
            v[:lag] = np.nan
        if lag < 0:
            v[lag:] = np.nan
        mask = np.isfinite(v)
        with np.load(SCR / f"{c}-prelocation.npz") as d:
            past = d["cells" if which == "cell" else "points"][:, keep]
        o = {**o, "ok": mask, "raw": np.clip(v - past, -bound[keep], bound[keep])}
        assert mask.any(0).all()
    w, _, g, i, _, tr, t, given, _, hist, y = st
    ids = o["index"]
    n = len(tr.c)
    start = time.monotonic()
    proof = blank()
    path = transport(st, proof)
    # Chronological rows without forming the inverse of an unsteady map.
    rng = np.random.default_rng(9384)
    probe = rng.normal(size=(n, 4))
    state = probe.copy()
    live = eye(n, format="csr")
    mask = o["ok"]
    j, a = np.nonzero(mask)
    maps = []
    traces = []
    for k in range(NT + 1):
        if k:
            for p in path[k - 1]:
                live = (p @ live).tocsr()
                # Track and check the cumulative effect of roundoff pruning.
                live.data[live.data < 1e-16] = 0.0
                live.eliminate_zeros()
                state = p @ state
        indices = ids[mask[k]]
        maps.append(live[indices, :])
        traces.append(state[indices])
    Y = vstack(maps, format="csr")
    direct = np.max(abs(Y @ probe - np.vstack(traces)))
    endpoint = np.max(abs(live @ probe - state))
    assert max(direct, endpoint) < 1e-11
    assert len(j) == Y.shape[0] and (t[i - NT + j] <= t[i]).all()
    obs = o["raw"][mask]
    mean = o["scale"]
    scale = np.maximum(mean, 1.0)
    # Reach-mean concentration BEFORE the transport interval.
    source = np.maximum(hist[0, g.net.channel_of], 0.0)
    assert np.isfinite(source).all()
    weight = 1.0 / np.sqrt(mask.sum(0)[a])
    x = Y.multiply(weight[:, None]).tocsr()
    # Structural support and numerical rank use different definitions.
    gram = (x @ x.T).toarray()
    roots = eigvalsh(gram, overwrite_a=True, check_finite=False)
    assert roots[0] > -1e-9
    proof.update(
        direct=float(direct),
        terminal=float(endpoint),
        observations=len(a),
        nx=n,
        sparse=int(Y.nnz),
        final=int(live.nnz),
        structural=int(structural_rank(Y)),
        rank=int((roots > 1.0e-10 * roots[-1]).sum()),
        effective=float(np.sum(roots / (1.0 + roots))),
        maximum=float(roots[-1]),
        minimum=float(roots[0]),
        tests={},
    )

    # One nuisance parameter for each instrument. A shared offset is a
    # random effect on a complete record, not 100 independent offsets.
    def run(fraction=False, bias=0.0, tau=0.0, penalty=1.0, omit=-1):
        use = np.ones(len(a), bool) if omit < 0 else a != omit
        decay = np.exp(-j * DT / tau) if tau else np.ones(len(a))
        mult = source if fraction else np.ones(n)
        norm = scale[a] if fraction else np.ones(len(a))
        M = (
            Y.multiply(mult[None, :])
            .multiply((decay * weight / norm * use)[:, None])
            .tocsr()
        )
        d = obs / norm * weight * use

        def precision(z):
            if not bias:
                return z
            # Invert I + bias^2 U U' with orthonormal station columns U.
            return (
                z - bias**2 / (1.0 + bias**2) * weight * np.bincount(a, weight * z)[a]
            )

        op = LinearOperator(
            (n, n), matvec=lambda v: penalty * v + M.T @ precision(M @ v), dtype=float
        )
        b = M.T @ precision(d)
        sol, info = cg(op, b, rtol=1.0e-10, maxiter=500)
        normerr = np.linalg.norm(op @ sol - b) / (1.0 + np.linalg.norm(b))
        assert info == 0 and normerr < 1.0e-8
        result = sol * mult
        y = Y @ result * decay
        end = np.exp(-NT * DT / tau) if tau else 1.0
        change = end * (live @ result)
        influence = (
            (live @ (Y.T @ (weight**2 * decay * use))) * end / penalty / (1.0 + bias**2)
        )
        return y, np.stack([change, np.clip(influence, 0.0, 1.0)]), float(normerr)

    options = {}
    for tag, f, b, tau, p in [
        ("frac", True, 0.0, 0.0, 1.0),
        ("both", True, 1.0, 0.0, 1.0),
        ("dense", True, 0.0, 0.0, 2.0),
        ("offset", False, 1.0, 0.0, 1.0),
    ]:
        y, update, err = run(f, b, tau, p)
        proof["tests"][tag] = err
        if not which:
            with np.load(SCR / "echo" / (c + "-weights.npz")) as d:
                np.testing.assert_allclose(d["echo" + tag], update, atol=1e-9)
        else:
            options[tag + which] = update
    return options, proof


def generate(c):
    st, o = observations(c)
    items = {}
    proof = {}
    for k in ["", "up", "down", "early", "late", "cell"]:
        a, b = make(c, st, o, k)
        items.update(a)
        proof[k or "control"] = b
        print(c, k, len(items), flush=True)
    pack("shake", c, st, o, items, proof)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        generate(sys.argv[1])
    else:
        carry_run.run(sys.argv[1], sys.argv[2:], "shake")
