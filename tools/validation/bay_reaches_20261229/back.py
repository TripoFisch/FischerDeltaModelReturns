"""Repeat the reverse paths and single-cell support under input uncertainty."""

from admit import observations, pack, NT, DT, carry_run
from regional import SCR, design
from renew import transport, blank, T
import numpy as np
import sys


def prepare(c):
    st, o = observations(c)
    w, _, g, i, _, tr, clock, given, _, _, y = st
    check = blank()
    path = transport(st, check)
    ids, _, valid, errs, limit = design(st, c)
    keep = valid.any(0)
    ids = ids[keep]
    cap = limit[keep]
    y = y[:, keep]
    with np.load(SCR / (c + "-prelocation.npz")) as f:
        point = f["points"][:, keep]
        cell = f["cells"][:, keep]
    v = (w.volume[i - NT : i + 1].astype(float) / g.net.n)[:, g.net.channel_of]
    X = np.zeros((len(tr.c), 12))
    bag = {}

    def add(k, scale=1.0, shift=0):
        r = scale * np.roll(y, shift, axis=0)
        if shift < 0:
            r[shift:] = np.nan
        if shift > 0:
            r[:shift] = np.nan
        ok = np.isfinite(r)
        delta = np.clip(
            np.where(ok, r - (cell if k == "cell" else point), 0.0), -cap, cap
        )
        field = np.zeros((2, len(X)))
        field[0, ids] = delta.sum(0) / ok.sum(0)
        field[1, ids] = 1.0
        bag[k] = dict(valid=ok, x=delta, local=field)

    add("nom")
    add("up", 1.03)
    add("down", 0.97)
    add("early", shift=-3)
    add("late", shift=3)
    add("cell")
    factor = -np.expm1(-DT / T)
    for k in range(NT, -1, -1):
        for j, d in enumerate(bag.values()):
            loc = ids[d["valid"][k]]
            X[loc, 2 * j] += factor * (d["x"][k, d["valid"][k]] - X[loc, 2 * j])
            X[loc, 2 * j + 1] += factor * (1.0 - X[loc, 2 * j + 1])
        if k:
            steps = path[k - 1]
            for m in reversed(range(len(steps))):
                delta = (v[k] - v[k - 1]) / len(steps)
                before = v[k - 1] + delta * m
                after = v[k - 1] + delta * (m + 1)
                X = (steps[m].T @ (after[:, None] * X)) / before[:, None]
    for seq in path:
        for P in seq:
            X = P @ X
    result = {}
    with (
        np.load(SCR / "renew" / (c + "-weights.npz")) as f,
        np.load(SCR / "passage" / (c + "-weights.npz")) as g,
    ):
        for j, (name, z) in enumerate(bag.items()):
            a = X[:, 2 * j : 2 * j + 2].T
            b = g["floathalf"] if name == "nom" else f["move" + name]
            result["back" + name] = a
            result["twice" + name] = 0.5 * (a + b)
            result["immobile" + name] = z["local"]
        for h, t in [("back", "pasthalf"), ("twice", "pastmeethalf")]:
            np.testing.assert_allclose(
                result.pop(h + "nom"), g[t], atol=1e-10, rtol=1e-12
            )
    with np.load(SCR / "checkflow" / (c + "-weights.npz")) as f:
        np.testing.assert_allclose(result.pop("immobilenom"), f["loadzero"], atol=1e-10)
    pack("back", c, st, o, result, check)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        prepare(sys.argv[1])
    else:
        carry_run.run(sys.argv[1], sys.argv[2:], "back")
