"""Transport, distance and inverse analyses. All inputs stop at the issue."""

from water_weights import (
    DT,
    LinearOperator,
    NT,
    SCR,
    cg,
    design,
    dijkstra,
    history,
    np,
    operators,
    save,
    sys,
)
from scipy.sparse import coo_matrix


def contact(P, ix, mask, r, n):
    """A tagged water parcel remembers its last instrument contact."""
    x = np.zeros((n, 4))
    for k in range(NT + 1):
        if k > 0:
            for p in P[k - 1]:
                x = p @ x
        valid = mask[k]
        j = ix[valid]
        x[j, 0] = r[k, valid]
        x[j, 1] = 1.0
        x[j, 2] = (NT - k) * DT / 3600
        x[j, 3] = r[k, valid] ** 2
    weight = x[:, 1]
    assert np.min(weight) >= 0 and np.max(weight) < 1 + 1e-10
    assert np.max(x[:, 0] ** 2 - x[:, 1] * x[:, 3]) <= 1e-6
    smooth = np.zeros(n)
    ok = weight > 1e-9
    smooth[ok] = x[ok, 2] / weight[ok]
    assert max(smooth) < 25.00001 and min(smooth) >= 0
    return x[:, 0], weight, smooth


def invert(P, ix, mask, r, n, proof):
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
                z[k] = x[ix]
        return z * scale if trace else x

    def transpose(x):
        y = np.zeros(n)
        observed = x * scale
        for k in reversed(range(NT + 1)):
            y[ix] += observed[k]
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
    for tag, penalty in [("inverse", 1.0), ("penalized", 4.0)]:
        op = LinearOperator(
            (n, n), matvec=lambda x: transpose(advance(x)) + penalty * x, dtype=float
        )
        b = transpose(r * scale)
        x, info = cg(op, b, rtol=1e-9, maxiter=100)
        assert info == 0
        s = np.linalg.norm(advance(x) - r * scale)
        old = np.linalg.norm(r * scale)
        assert s <= old + 1e-8
        proof[tag] = dict(prior=old, residual=s, normal=np.linalg.norm(op @ x - b))
        influence = advance(transpose(mask * scale) / penalty, False)
        # Use prior adjoint exposure as a bounded overlap weight.
        out[tag] = (advance(x, False), np.clip(influence, 0, 1))
    return out


def footprints(st, ix, j, mask, stats):
    """Waterway lengths, ending each path at a disconnected boundary."""
    w, _, g, i, _, tr, clock, given = st[:8]
    net = g.net
    a, b = net.face_left, net.face_right
    src = np.r_[a, net.end_cell]
    dst = np.r_[b, net.end_node + len(net.channel_of)]
    gap = np.r_[net.dx[a], net.dx[net.end_cell] / 2]
    graph = coo_matrix(
        (gap, (src, dst)), shape=(len(net.channel_of) + net.nodes,) * 2
    ).tocsr()
    d = dijkstra(graph, directed=False, indices=ix)[:, : len(net.channel_of)]
    lengths = net.length[j]
    f = np.array([s[2] for s in given]) / lengths
    q = w.flow[i - NT + 1 : i + 1, j, :].astype(float)
    speed = (
        (q[:, :, 0] * (1 - f) + q[:, :, 1] * f)
        * lengths
        / w.volume[i - NT + 1 : i + 1, j]
    )
    # Median velocity over each 15 minutes, then integrate signed travel.
    v = np.median(speed.reshape(-1, 3, len(j)), axis=1) * 3 * DT
    path = np.vstack([np.zeros(len(j)), np.cumsum(v, axis=0)])
    span = np.ptp(path, axis=0)
    through = np.sum(abs(v), axis=0)
    stats["span_m"] = span.tolist()
    stats["gross_m"] = through.tolist()
    ch = net.channel_of[None, :] == j[:, None]
    fields = {}
    for name, rad, same in [
        ("tour", span, False),
        ("grosspath", through, False),
        ("cellpath", span, True),
        ("reach", None, True),
    ]:
        if rad is None:
            wt = ch.astype(float)
        else:
            ratio = d / np.maximum(net.dx[ix], rad)[:, None]
            wt = np.where(ratio <= 3, np.exp(-0.5 * ratio * ratio), 0.0)
            if same:
                wt *= ch
        wt *= mask.any(axis=0)[:, None]
        wt /= np.maximum(1.0, wt.sum(axis=0))[None, :]
        fields[name] = wt
    return fields


def prepare(c):
    st, _ = history(c)
    w, _, g, i, _, tr = st[:6]
    ix, j, mask, r, limit = design(st, c)
    n = len(tr.c)
    P, proof = operators(st)
    inputs = {}
    proof["max_correction"] = limit.tolist()
    proof["gauge_cells"] = ix.tolist()
    for method, wt in footprints(st, ix, j, mask, proof).items():
        active = wt.sum(axis=0)
        for key in (
            ["point", "cell", "mean", "median"] if method == "reach" else ["point"]
        ):
            if key == "median":
                val = np.array(
                    [
                        np.median(e[m]) if m.any() else 0
                        for e, m in zip(r["point"].T, mask.T)
                    ]
                )
            else:
                val = r[key].sum(0) / np.maximum(1, mask.sum(0))
            inputs[method if method != "reach" else method + key] = (val @ wt, active)
    shift, wgt, hours = contact(P, ix, mask, r["point"], n)
    proof["contact_volume_m3"] = tr.v @ wgt
    proof["age_hours"] = tr.v @ (wgt * hours) / (tr.v @ wgt)
    inputs["contact"] = (shift, wgt)
    inputs["contacthalf"] = (0.5 * shift, 0.5 * wgt)
    # Two additional controls test transported zero and repeated unit contacts.
    blank, unit, _ = contact(P, ix, mask, r["point"] * 0, n)
    np.testing.assert_array_equal(blank, 0.0)
    np.testing.assert_array_equal(wgt, unit)
    check, _, _ = contact(P, ix, mask, r["point"] * 0 + 1, n)
    np.testing.assert_allclose(check, wgt, atol=1.0e-12)
    inputs["cloudzero"] = (blank, unit * 0)
    inputs.update(invert(P, ix, mask, r["point"], n, proof))
    save(c + "-weights.json", proof)
    prepared = {k: np.stack(pair) for k, pair in inputs.items()}
    assert all(
        v.shape == (2, n)
        and np.isfinite(v).all()
        and v[1].min() >= 0
        and v[1].max() <= 1 + 1e-9
        for v in prepared.values()
    )
    np.savez_compressed(SCR / (c + "-weights.npz"), **prepared)
    print(c, proof["age_hours"], proof["transpose_error"], proof["inverse"])


if __name__ == "__main__":
    for c in sys.argv[1:]:
        prepare(c)
