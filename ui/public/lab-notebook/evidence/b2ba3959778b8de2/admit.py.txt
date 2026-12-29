"""Observation support and water-path checks. No post-issue readings."""

import numpy as np
import sys
from scipy.sparse import diags
from regional import (
    history,
    design,
    conductance,
    weights,
    grounds,
    NT,
    DT,
    SCR,
    save,
    digest,
)
import carry_run
from unittest.mock import patch


def supported(a, allow):
    # Take the discrepancy remaining in every alternative.
    minimum = np.minimum.reduce(a)
    maximum = np.maximum.reduce(a)
    return np.where(allow, np.maximum(minimum, 0.0) + np.minimum(maximum, 0.0), 0.0)


def observations(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, given, held, hist, y = st
    u = g.net
    ids, channels, valid, error, bound = design(st, c)
    use = valid.any(0)
    anchor = ids[use]
    channels = channels[use]
    obs = y[:, use]
    ok = valid[:, use]
    residual = error["point"][:, use]
    with np.load(SCR / f"{c}-prelocation.npz") as p:
        past = p["points"][:, use]
        np.testing.assert_array_equal(clock[i - NT : i + 1], p["t"])

    def mean(x, subset=ok):
        return np.where(subset, x, 0.0).sum(0) / np.maximum(subset.sum(0), 1)

    r = mean(residual)
    motion = w.flow[i - NT : i + 1, channels, :].mean(2)

    def paired(q):
        halves = [ok & (s * q > 0) for s in (1, -1)]
        return supported(
            [mean(residual, q) for q in halves],
            np.minimum.reduce([m.sum(0) for m in halves]) >= 12,
        )

    def trim(x):
        return np.sign(x) * np.maximum(0, abs(x) - 0.03 * mean(obs))

    around = [mean(error[a][:, use]) for a in ("mean", "point", "cell")]
    op = trim(supported(around, np.ones(len(r), bool)))
    # Single attached channel or a stage/flow boundary. A node with a
    # lateral diversion is external even when its stage is not imposed.
    deg = np.bincount(u.end_node, minlength=u.nodes)
    extra = np.asarray(g.qext_at)
    exposed = (
        (deg <= 1)
        | u.is_boundary.astype(bool)
        | np.isin(np.arange(u.nodes), extra[extra >= 0])
    )
    x = np.array([a[2] for a in given])[use]
    dx = u.length[channels] / u.n[channels]
    edge = ((x < dx / 2) & exposed[u.up[channels]]) | (
        (x > u.length[channels] - dx / 2) & exposed[u.down[channels]]
    )
    result = dict(
        value=r,
        offset=trim(r),
        pair=trim(paired(motion)),
        phase=trim(paired(motion - motion.mean(0))),
        op=op,
        edge=edge,
        scale=mean(past),
        q=motion,
        ok=ok,
        raw=residual,
        index=anchor,
    )
    return st, result


def pack(key, c, st, obs, options, stats):
    tr = st[5]
    q = st[0].volume[st[3]].astype(float) / st[2].net.n
    vol = q[st[2].net.channel_of]
    stats.update(
        issue=int(st[6][st[3]]), anchors=[int(v) for v in obs["index"]], shapes={}
    )
    for name, x in options.items():
        assert x.shape == (2, len(tr.c)) and np.isfinite(x).all()
        assert x[1].min() > -1e-9 and x[1].max() < 1.000001
        stats["shapes"][name] = dict(
            digest=digest(list(x)),
            coverage=float(vol @ x[1] / vol.sum()),
            positive=int((x[0] > 0).sum()),
            largest=float(abs(x[0]).max()),
            negative=int((x[0] < 0).sum()),
        )
    d = SCR / key
    d.mkdir(exist_ok=True)
    np.savez_compressed(d / (c + "-weights.npz"), **options)
    save(c + "-" + key + "-predictors.json", stats)
    print(c, key, len(obs["index"]), len(options), flush=True)


def prepare(c):
    st, b = observations(c)
    w, _, g, i, _, tr = st[:6]
    ids = b["index"]
    A, inn, out, vol, stats = conductance(st)
    sym = 0.5 * (A + A.T)
    leak = 0.5 * (inn + out)
    decay = vol / (NT * DT)
    stable = weights(sym, leak, ids)
    mid = weights(sym, leak + decay, ids)
    short = weights(sym, leak + 2 * decay, ids)
    geo = grounds(st, np.array([], int), ids, np.ones(len(ids), bool))
    # Releasing one anchor is one scalar Schur update after solving
    # for all the other free cells. Explicitly re-solve for verification.
    lap = diags(np.asarray(sym.sum(1)).ravel() + leak) - sym
    schur = (lap @ stable)[ids, :]
    assert np.min(schur.diagonal()) > 0
    leave = np.eye(len(ids)) - schur / schur.diagonal()[:, None]
    assert leave.min() >= -1e-7 and leave.sum(1).max() <= 1.000001
    for j in sorted({0, len(ids) // 2, len(ids) - 1}):
        sel = np.arange(len(ids)) != j
        np.testing.assert_allclose(
            weights(sym, leak, ids[sel])[ids[j]], leave[j, sel], atol=1e-7
        )
    r = b["value"]
    other = leave @ r
    shared = supported([r, other], np.ones(len(ids), bool))
    confidence = np.maximum(
        0.0, 1 - abs(other - r) / np.maximum(abs(other) + abs(r), 1.0e-9)
    )
    # No additive extrapolation larger than the original residual on
    # the saltier side. Monotone, fractional response on the fresh side.
    ratio = np.minimum(1.0, tr.c[:, None] / np.maximum(1.0e-9, b["scale"][None, :]))

    def pair(a, x, rel=False, valid=None):
        if valid is not None:
            a = a * valid[None, :]
        return np.array([(a * ratio if rel else a) @ x, a.sum(1)])

    def barrier(with_decay, law):
        a = sym.tocoo(copy=True)
        x, y = tr.c[a.row], tr.c[a.col]
        if law == 1:
            k = np.minimum(x, y) / np.maximum(np.maximum(x, y), 1.0e-9)
        elif law == 2:
            k = 1.0 / (1 + abs(x - y) / np.maximum(0.5 * (x + y), 1.0e-9))
        else:
            k = np.zeros_like(x)
        a.data *= k
        a.eliminate_zeros()
        if a.nnz == 0:
            z = np.zeros_like(stable)
            z[ids, np.arange(len(ids))] = 1.0
            return z
        return weights(a.tocsr(), leak + decay * with_decay, ids)

    empty = barrier(1, 0)
    assert abs(empty.sum() - len(ids)) < 1.0e-8
    options = {
        "caparea": pair(geo, r, True),
        "capflow": pair(stable, r, True),
        "capone": pair(mid, r, True),
        "capshort": pair(short, r, True),
        "capped": pair(short, b["offset"], True),
        "capjoint": pair(short, b["pair"], True, b["pair"] != 0),
        "captidal": pair(short, b["phase"], True, b["phase"] != 0),
        "capweak": pair(mid, b["pair"], True),
        "capedge": pair(short, r, True, ~b["edge"]),
        "loadpath": pair(stable, shared, True),
        "loadblend": pair(stable, r, True, confidence),
        "loadnear": pair(short, r, True, confidence),
        "loadsolo": pair(short, r, True, np.where(leave.sum(1) < 0.5, 1.0, confidence)),
        "loadop": pair(mid, b["op"], True, b["op"] != 0),
        "loadzero": pair(empty, r),
        "loadcliff": pair(barrier(0, 1), r),
        "loadfront": pair(barrier(1, 1), r, True),
        "loadratio": pair(barrier(1, 2), r, True),
    }
    for key in ("capflow", "capone", "capshort"):
        options["nrel" + key] = options[key]
    stats.update(
        anchors_adjacent_to_external=ids[b["edge"]].tolist(),
        mean=r.tolist(),
        prior=b["scale"].tolist(),
        confirmed=b["pair"].tolist(),
        phase=b["phase"].tolist(),
        same_operators=b["op"].tolist(),
        deleted_anchors=other.tolist(),
        confidence=confidence.tolist(),
    )
    pack("checkflow", c, st, b, options, stats)


def project(x, weight, v, c, method):
    if method != "neutral":
        return original(x, weight, v, c, method)
    # Eliminate a common offset per unit of observational support.
    # Shift concentration in absolute or relative units.
    support = weight * c if relative else weight
    use = support > 0
    d = np.maximum(x, -c)
    if abs(v @ d) < 1e-12 * (v @ c):
        return d
    assert np.any(use)
    lo, hi = 0.0, 0.0
    scale = max(abs(v @ d) / (v @ support), 1.0e-12)
    if v @ d > 0:
        hi = scale
        for _ in range(128):
            if v @ np.maximum(-c, x - support * hi) <= 0:
                break
            hi *= 2
        else:
            raise ValueError("No feasible neutral projection")
    else:
        lo = -scale
    for _ in range(80):
        mid = (lo + hi) / 2
        if v @ np.maximum(-c, x - mid * support) > 0:
            lo = mid
        else:
            hi = mid
    out = np.maximum(-c, x - hi * support)
    assert abs(v @ out) / (v @ c) < 1.0e-10
    return out


if __name__ == "__main__":
    c = sys.argv[1]
    if len(sys.argv) == 2:
        prepare(c)
    else:
        original = carry_run.sc.project
        with patch.object(carry_run.sc, "project", project):
            for tag in sys.argv[2:]:
                relative = tag.startswith("nrel")
                carry_run.run(c, [tag], "checkflow")
