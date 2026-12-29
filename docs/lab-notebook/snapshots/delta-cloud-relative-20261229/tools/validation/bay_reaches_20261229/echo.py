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


def make(c):
    st, o = observations(c)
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
        ("echo", False, 0, 0.0, 1.0),
        ("echooffset", False, 1.0, 0.0, 1.0),
        ("echocommon", False, 3.0, 0.0, 1.0),
        ("echofrac", True, 0.0, 0.0, 1.0),
        ("echoboth", True, 1.0, 0.0, 1.0),
        ("echoday", False, 0.0, NT * DT, 1.0),
        ("echotidal", True, 1.0, 0.5 * NT * DT, 1.0),
        ("echolight", False, 0.0, 0.0, 0.5),
        ("echodense", True, 0.0, 0.0, 2.0),
    ]:
        y, update, err = run(f, b, tau, p)
        sample = dict(
            normal=err,
            before=float(np.linalg.norm(obs * weight)),
            after=float(np.linalg.norm((obs - y) * weight)),
            omitted=[],
        )
        # Deliberately hold out one complete station at each end and the
        # midpoint of the recorded station list. This checks transferability.
        for ix in sorted(set([0, len(ids) // 2, len(ids) - 1])):
            yh, v, er = run(f, b, tau, p, ix)
            sel = a == ix
            sample["omitted"].append(
                dict(
                    cell=int(ids[ix]),
                    n=int(sel.sum()),
                    before=float(np.linalg.norm(obs[sel] * weight[sel])),
                    after=float(np.linalg.norm((obs[sel] - yh[sel]) * weight[sel])),
                    error=er,
                )
            )
        proof["tests"][tag] = sample
        if tag == "echo":
            with np.load(SCR / (c + "-resist.npz")) as z:
                ref = z["controlcloud"]
            proof["reference_maximum"] = float(np.max(abs(ref - update)))
            np.testing.assert_allclose(ref, update, atol=1e-5, rtol=1e-7)
        else:
            options[tag] = update
    # CPU cost is a diagnostic, not part of the mathematics.
    print(
        c,
        n,
        len(obs),
        proof["rank"],
        proof["effective"],
        "seconds",
        round(time.monotonic() - start, 2),
    )
    pack("echo", c, st, o, options, proof)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        make(sys.argv[1])
    else:
        carry_run.run(sys.argv[1], sys.argv[2:], "echo")
