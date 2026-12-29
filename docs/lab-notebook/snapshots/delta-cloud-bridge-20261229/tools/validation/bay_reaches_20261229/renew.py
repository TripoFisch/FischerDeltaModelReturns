"""Chronological restart tests at the prior clock only."""

from admit import observations, pack, NT, DT, carry_run
from regional import SCR, design
from water_weights import links, transition
from scipy.sparse import diags
import numpy as np
import sys

T = 0.5 * 12.4206 * 3600.0
CHANGES = ["nom", "up", "down", "early", "late", "cell"]


def blank():
    return dict(rounding=0.0, substeps=0)


def transport(st, proof):
    w, _, g, i = st[:4]
    pairs = links(g.net)
    return [list(transition(w, g, k, pairs, proof)) for k in range(i - NT + 1, i + 1)]


def prepare(c):
    st, o = observations(c)
    w, _, g, i, _, tr, clock, given, _, _, y = st
    u = g.net
    check = blank()
    path = transport(st, check)
    allids, channels, valid, errs, limit = design(st, c)
    keep = valid.any(0)
    ids = allids[keep]
    np.testing.assert_array_equal(ids, o["index"])
    ix = channels[keep]
    y = y[:, keep]
    v = (w.volume[i - NT : i + 1].astype(float) / u.n)[:, ix]
    end = w.flow[i - NT : i + 1, ix, :].astype(float)
    absc = np.array([x for _, j, x in given])[keep]
    pick = (absc > 0.5 * u.length[ix]).astype(int)
    near = np.abs(end[:, np.arange(len(ix)), pick])
    through = 0.5 * np.sum(abs(end), 2)
    with np.load(SCR / (c + "-prelocation.npz")) as f:
        point = f["points"][:, keep]
        cell = f["cells"][:, keep]
    ok = o["ok"]
    raw = o["raw"]
    cap = limit[keep]
    bag = {}

    def entry(name, x, mask=ok, seconds=DT, time=T):
        safe = np.where(mask, np.clip(x, -cap, cap), 0.0)
        z = -np.expm1(-np.asarray(seconds) / time) * mask
        bag[name] = (safe, z)

    def stress(name, scale=1.0, lag=0):
        z = np.roll(y, lag, axis=0) * scale
        if lag > 0:
            z[:lag] = np.nan
        if lag < 0:
            z[lag:] = np.nan
        mask = np.isfinite(z)
        xcell = cell if name == "cell" else point
        delta = np.clip(z - xcell, -cap, cap)
        med = np.nanmedian(delta, axis=0)
        assert np.isfinite(med).all()
        entry("move" + name, delta, mask)
        entry("med" + name, np.broadcast_to(med, y.shape), mask)
        entry(
            "rel" + name, np.clip(delta / np.maximum(1.0, o["scale"]), -1.0, 1.0), mask
        )

    for k, s, h in zip(CHANGES, [1.0, 1.03, 0.97, 1.0, 1.0, 1.0], [0, 0, 0, -3, 3, 0]):
        stress(k, s, h)
    entry("pulsefix", raw, seconds=900.0)

    def elapsed(speed, bound):
        return np.minimum(bound, v / np.maximum(1.0e-9, speed))

    for name, speed, bound in (
        ("through", through, 900),
        ("five", through, 300),
        ("near", near, 900),
    ):
        dur = elapsed(speed, bound)
        check[name] = dict(
            samples=int(ok.sum()),
            limited=int(np.sum(ok & (dur < bound))),
            mean=float(dur[ok].mean()),
        )
        entry("pulse" + name, raw, seconds=dur)
    # Never fill a gap longer than one ordinary CDEC EC interval.
    mask = ok.copy()
    residual = raw.copy()
    continuous = y.copy()
    left = y.copy()
    for j in (1, 2):
        sel = ok[:-3] & ok[3:] & ~ok[j : j + NT - 2]
        Tj = slice(j, j + NT - 2)
        a = j / 3.0
        mask[Tj] |= sel
        left[Tj][sel] = y[:-3][sel]
        for arr in (residual, continuous):
            arr[Tj][sel] = (1.0 - a) * arr[:-3][sel] + a * arr[3:][sel]
    check["added"] = int(mask.sum() - ok.sum())
    for name, r in [
        ("hold", left - point),
        ("dif", residual),
        ("linear", continuous - point),
    ]:
        assert np.isfinite(r[mask]).all()
        entry("bridge" + name, r, mask)
        entry("cycle" + name, r, mask, time=2 * T)
    changes = np.stack([v[0] for v in bag.values()], axis=2)
    factor = np.stack([v[1] for v in bag.values()], axis=2)
    n = len(tr.c)
    X = np.zeros((n, 2 * len(bag)))
    for k in range(NT + 1):
        if k:
            for P in path[k - 1]:
                X = P @ X
        X[ids, ::2] += factor[k] * (changes[k] - X[ids, ::2])
        X[ids, 1::2] += factor[k] * (1.0 - X[ids, 1::2])
    opts = {}
    for j, key in enumerate(bag):
        inc = X[:, 2 * j]
        if key.startswith("rel"):
            inc = inc * tr.c
        opts[key] = np.array([inc, X[:, 2 * j + 1]])

    def arrays(group):
        with np.load(SCR / group / (c + "-weights.npz")) as p:
            return {k: p[k] for k in p.files}

    direct = arrays("passage")
    for a, b in zip(
        ["movenom", "mednom", "relnom"], ["floathalf", "floatmedhalf", "floatrelhalf"]
    ):
        np.testing.assert_allclose(opts.pop(a), direct[b], rtol=2.0e-12, atol=1.0e-12)
    local = arrays("stability")["onlymud"]
    wide = arrays("safe")["leastref"]
    with np.load(SCR / (c + "-resist.npz")) as f:
        inverse = f["controlcloud"]

    def join(a, b):
        return a + (1.0 - a[1]) * b

    np.testing.assert_allclose(join(inverse, local), wide, atol=1.0e-10)
    tag = direct["floathalf"]
    for x, m in [("wide", wide), ("est", local), ("sparse", inverse)]:
        opts["mix" + x] = join(m, tag)
        opts["mov" + x] = join(tag, m)
        opts["sym" + x] = 0.5 * (opts["mix" + x] + opts["mov" + x])
    steady = arrays("regional")["fluxone"]
    for suffix, desc in [("fast", "now"), ("hour", "lag")]:
        a, b = [direct[k + suffix][1].clip(0.0, 1.0) for k in ["float", "past"]]
        for name, m in [
            ("joint", a * b),
            ("bound", np.minimum(a, b)),
            ("geo", np.sqrt(a * b)),
        ]:
            opts["counter" + name + desc] = steady * m
    pack("renew", c, st, o, opts, check)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        prepare(sys.argv[1])
    else:
        carry_run.run(sys.argv[1], sys.argv[2:], "renew")
