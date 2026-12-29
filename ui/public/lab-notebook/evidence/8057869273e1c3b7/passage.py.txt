"""Test a time-ordered alternative to time-averaged salt transport."""

import sys
import numpy as np
from admit import observations, pack, NT, DT, carry_run
from water_weights import links, transition
from scipy.sparse import diags


def prepare(c):
    st, o = observations(c)
    w, _, g, i, _, tr, clock = st[:7]
    net = g.net
    proof = dict(
        substeps=0, rounding=0.0, max_reverse=0.0, max_forward=0.0, pairing=0.0
    )
    v = (w.volume[i - NT : i + 1].astype(float) / net.n)[:, net.channel_of]
    pairs = links(net)
    n = len(tr.c)
    ids = o["index"]
    path = []
    # Adjoint under the two different water-volume inner products.
    # Use transpose of the actual directed mass, never change a flow sign.
    for j in range(NT):
        matrices = list(transition(w, g, i - NT + j + 1, pairs, proof))
        period = []
        a = v[j]
        for h, P in enumerate(matrices, 1):
            b = v[j] + (v[j + 1] - v[j]) * h / len(matrices)
            R = (diags(1.0 / a) @ P.T @ diags(b)).tocsr()
            for name, M in [("max_forward", P), ("max_reverse", R)]:
                assert M.data.min() >= 0.0
                total = np.asarray(M.sum(1)).ravel()
                proof[name] = max(proof[name], float(total.max()))
                assert proof[name] < 1 + 1e-9
                np.testing.assert_allclose(
                    M @ np.ones(n) + 1.0 - total, 1.0, atol=1e-11, rtol=0
                )
            y = v[j] / v[j].max()
            direct = (b * (P @ tr.c)) @ y
            inverse = (a * tr.c) @ (R @ y)
            proof["pairing"] = max(
                proof["pairing"], float(abs(direct - inverse) / (1.0 + abs(direct)))
            )
            period.append((P, R))
            a = b
        path.append(period)
    assert proof["pairing"] < 1e-12
    ok = o["ok"]
    raw = o["raw"]
    tidemean = np.nanmedian(np.where(ok, raw, np.nan), axis=0)
    # Keep an additive tracer, its coverage, a robust alternative and
    # a co-moving fractional innovation. The latter is capped at unity.
    updates = np.stack(
        [
            raw,
            np.ones_like(raw),
            np.broadcast_to(tidemean, raw.shape),
            np.clip(raw / np.maximum(1.0, o["scale"][None, :]), -1.0, 1.0),
        ],
        axis=2,
    )

    def traverse(backwards=False, inject=True, start=None):
        x = np.zeros((n, 13)) if start is None else start.copy()
        gain = np.array(
            [1.0, -np.expm1(-DT / 3600), -np.expm1(-DT / (0.5 * 12.4206 * 3600))]
        )

        # Missing timestamps leave the parcel unchanged. A time constant
        # refers to contact under a sampled five-minute observation.
        def observe(k):
            if not inject:
                return
            idx = ids[ok[k]]
            part = updates[k, ok[k]]
            for j, z in enumerate(gain):
                sel = slice(4 * j, 4 * j + 4)
                x[idx, sel] += (part - x[idx, sel]) * z

        observe(NT if backwards else 0)
        for j in range(NT - 1, -1, -1) if backwards else range(NT):
            for P, R in reversed(path[j]) if backwards else path[j]:
                x = (R if backwards else P) @ x
            observe(j if backwards else j + 1)
        assert not np.any(x[:, -1])
        assert x[:, [1, 5, 9]].min() >= 0 and x[:, [1, 5, 9]].max() <= 1 + 1.0e-8
        return x

    ahead = traverse()
    prior = traverse(True)
    replay = traverse(inject=False, start=prior)
    # Cycle the same clock in concentration space only, with no re-injection.
    # The two endpoint water volumes need not be identical. Restrict the
    # tagged part to the smaller volume at the artificial seam.
    overlap = np.minimum(1.0, v[-1] / v[0])
    proof["cycle_lost"] = float(1.0 - (overlap @ v[0]) / v[-1].sum())
    repeated = traverse(inject=False, start=ahead * overlap[:, None])
    options = {}

    def pair(name, y, j, method=0):
        z = y[:, 4 * j + method]
        if method == 3:
            z = z * tr.c
        options[name] = np.array([z, y[:, 4 * j + 1]])

    for j, kind in enumerate(["fast", "hour", "half"]):
        pair("float" + kind, ahead, j)
        pair("floatmed" + kind, ahead, j, 2)
        pair("floatrel" + kind, ahead, j, 3)
        pair("past" + kind, replay, j)
        pair("pastmeet" + kind, 0.5 * (replay + ahead), j)
    pair("pastagain", repeated, 0)
    pair("pastlag", 0.5 * (repeated + ahead), 0)
    # Agreement without inventing support in disconnected cells.
    reach = np.minimum(ahead[:, 1], replay[:, 1])

    def norm(tag):
        return tag[:, 0] / np.maximum(1.0e-12, tag[:, 1])

    options["pastshared"] = np.array(
        [0.5 * reach * (norm(ahead) + norm(replay)), reach]
    )
    pack("passage", c, st, o, options, proof)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        prepare(sys.argv[1])
    else:
        carry_run.run(sys.argv[1], sys.argv[2:], "passage")
