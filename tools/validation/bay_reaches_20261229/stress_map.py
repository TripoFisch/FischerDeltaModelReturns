"""Perturb additional prelaunch station information only. Keep the base analysis fixed."""

from water_weights import (
    LinearOperator,
    NC,
    NT,
    SCR,
    cg,
    csr_matrix,
    design,
    history,
    np,
    operators,
    save,
    sys,
)


def invert(P, ix, mask, r, n, proof, tag, penalty=1.0, rows=None, terminal=None):
    # A and A^T use the same precomputed five-minute water maps.
    # Weight each gauge-day equally rather than each raw sample equally.
    scale = mask / np.sqrt(np.maximum(mask.sum(axis=0), 1))

    def advance(x, trace=True):
        z = np.empty_like(r) if trace else None
        for k in range(NT + 1):
            if k:
                for p in P[k - 1]:
                    x = p @ x
            if trace:
                z[k] = x[ix] if rows is None else rows[k] @ x
        return z * scale if trace else x

    def transpose(x):
        y = np.zeros(n)
        observed = x * scale
        for k in reversed(range(NT + 1)):
            if rows is None:
                y[ix] += observed[k]
            else:
                y += rows[k].T @ observed[k]
            if k:
                for p in reversed(P[k - 1]):
                    y = p.T @ y
        return y

    rng = np.random.default_rng(281)
    u, v = rng.standard_normal(n), rng.standard_normal(r.shape)
    test = float(abs(advance(u).ravel() @ v.ravel() - u @ transpose(v)))
    assert test < 1e-9
    proof["transpose_error"] = test
    out = {}
    if mask.size:
        op = LinearOperator(
            (n, n), matvec=lambda x: transpose(advance(x)) + penalty * x, dtype=float
        )
        b = transpose(r * scale)
        x, info = cg(op, b, rtol=1e-9, maxiter=100)
        assert info == 0
        if terminal is not None:
            vv = terminal.copy()
            for ps in reversed(P):
                for transition in reversed(ps):
                    vv = transition.T @ vv
            inv, ok = cg(op, vv, rtol=1e-9, maxiter=100)
            assert ok == 0
            x = x - inv * ((vv @ x) / (vv @ inv))
            assert abs(terminal @ advance(x, False)) < 1.0e-5
        s = np.linalg.norm(advance(x) - r * scale)
        old = np.linalg.norm(r * scale)
        assert s <= old + 1e-8
        proof[tag] = dict(prior=old, residual=s, normal=np.linalg.norm(op @ x - b))
        influence = advance(transpose(mask * scale) / penalty, False)
        # Use prior adjoint exposure as a bounded overlap weight.
        proof[tag]["used"] = int(mask.any(0).sum())
        out[tag] = (advance(x, False), np.clip(influence, 0, 1))
    return out


def prepare(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, sites, _, hist, data = st
    ix, j, initial, r, limit = design(st, c)
    n = len(tr.c)
    P, proof = operators(st)
    inputs = {}
    with np.load(SCR / (c + "-prelocation.npz")) as p:
        z = p["points"]

    def solve(tag, values, mask=initial, penalty=1.0, cells=None, terminal=None):
        inputs.update(
            invert(P, ix, mask, values, n, proof, tag, penalty, cells, terminal)
        )

    with np.load(SCR / (c + "-weights.npz")) as orig:
        inputs["inverse"] = orig["inverse"]
    solve("controlcloud", r["point"])
    np.testing.assert_array_equal(np.stack(inputs["controlcloud"]), inputs["inverse"])

    def fresh(tag, a, end=NT):
        eligible = np.isfinite(a)
        hours = eligible[1:].reshape(25, 12, NC).any(1).sum(0)
        gap = np.array(
            [np.diff(np.r_[0, np.flatnonzero(v), end]).max() for v in eligible.T]
        )
        ok = eligible & ((hours >= 20) & (gap <= 36))
        threshold = np.sum(np.where(ok, z + a, 0), 0) * 0.5 / np.maximum(1, ok.sum(0))
        err = np.clip(np.where(ok, a - z, 0.0), -threshold, threshold)
        solve(tag, err, mask=ok)

    for d in (1, 3, 6):
        y = data.copy()
        y[-d * 12 :] = np.nan
        fresh("lag" + str(d), y)
        if d <= 3:
            fresh("asof" + str(d), y, end=NT - d * 12)
    for key, s in [("plus3", 1.03), ("less3", 0.97)]:
        fresh(key, data * s)
    y = data.copy()
    for k in range(y.shape[1]):
        good = np.flatnonzero(np.isfinite(y[:, k]))
        if len(good) >= 2:
            y[good[-1], k] = y[good[-2], k]
    fresh("stale", y)
    for k in range(3):
        y = data.copy()
        y[:, k::3] = np.nan
        fresh("omit" + str(k), y)
    for k, p in zip(["penhalf", "penquart", "peneighth"], [0.5, 0.25, 0.125]):
        solve(k, r["point"], penalty=p)
    assert (
        np.max(
            np.diff(
                [
                    proof[k]["residual"]
                    for k in ("controlcloud", "penhalf", "penquart", "peneighth")
                ]
            )
        )
        < 1e-6
    )
    solve("closedfit", r["point"], terminal=tr.v)
    solve("cellfit", r["cell"])
    solve("meanfit", r["mean"])
    off = r["point"].sum(0) / np.maximum(1, initial.sum(0))
    solve("levelonly", initial * off)
    solve("waveonly", r["point"] - initial * off)
    dv = initial * np.gradient(z, axis=0)
    scale = np.sum(r["point"] * dv, 0) / np.maximum(1.0e-12, np.sum(dv * dv, 0))
    solve("phaseclean", r["point"] - dv * scale)
    predicted = np.where(initial, data - hist[:, j], 0)
    solve("levelmean", initial * (predicted.sum(0) / np.maximum(1, initial.sum(0))))
    # The transport state divides native channel volume among equal cells.
    equal = (w.volume[i].astype(float) / g.net.n)[g.net.channel_of]
    np.testing.assert_allclose(tr.v, equal, rtol=1.0e-6)
    ids, cols = np.where(j[:, None] == g.net.channel_of[None, :])
    H = csr_matrix((1 / g.net.n[j[ids]], (ids, cols)), shape=(NC, n))
    np.testing.assert_allclose(H @ np.ones(n), 1)
    solve("wholefit", r["mean"], cells=[H] * (NT + 1))
    prepared = {k: np.stack(pair) for k, pair in inputs.items()}
    assert all(
        v.shape == (2, n)
        and np.isfinite(v).all()
        and v[1].min() >= 0
        and v[1].max() <= 1 + 1e-9
        for v in prepared.values()
    )
    np.savez_compressed(SCR / (c + "-resist.npz"), **prepared)
    save(c + "-resist.json", proof)
    print(c, proof["transpose_error"], proof["penquart"], flush=True)


if __name__ == "__main__":
    for c in sys.argv[1:]:
        prepare(c)
