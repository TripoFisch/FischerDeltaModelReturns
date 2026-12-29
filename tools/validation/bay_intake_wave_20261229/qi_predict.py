"""Transport an already measured change while keeping each arrival causal."""

import numpy as np


def predict(v, j, mode, dest, selected):
    lag = 2 if dest == "ORF" else 5
    embargo = int(mode in ("civil", "embargo"))
    issue = j - embargo
    last = v[dest][issue[:, None] + np.arange(-23, 1)]
    complete = np.isfinite(last).all(1)
    lead = np.arange(1, 337)
    periodic = last[:, (lead + embargo - 1) % 24]
    current = last[:, -1:]
    hold = np.broadcast_to(current, periodic.shape)
    daily = np.broadcast_to(last.mean(1, keepdims=True), periodic.shape)

    def pulse(source, n, level=False):
        # Only hours already seen upstream at the launch can be added.
        length = max(0, n - embargo)
        out = np.zeros_like(hold)
        available = np.zeros_like(out, bool)
        if length:
            row = j[:, None] + lead[None, :length] - n
            initial = issue[:, None] - n if level else row - 24
            assert (
                (row <= issue[:, None]).all()
                and initial.min() >= 0
                and (initial <= issue[:, None]).all()
            )
            d = v[source][row] - v[source][initial]
            available[:, :length] = np.isfinite(d)
            out[:, :length] = np.where(np.isfinite(d), d, 0.0)
        return out, available

    direct, ok = pulse("WQ4", lag)
    spread = sum(pulse("WQ4", lag + i)[0] for i in (-1, 0, 1)) / 3
    raw = {
        "hold": hold,
        "mean": daily,
        "cycle": periodic,
        "direct": periodic + direct,
        "reverse": periodic - direct,
        "earlier": periodic + pulse("WQ5", lag + 7)[0],
        "spread": periodic + spread,
        "slow": periodic + pulse("WQ4", 2 * lag)[0],
        "selected": periodic + pulse("WQ4", selected[dest])[0],
        "latest": hold + pulse("WQ4", lag, True)[0],
    }
    support = {
        "launches": len(j),
        "complete": complete.sum(),
        "any_arrival": (ok.any(1) & complete).sum(),
        "whole_arrival": (ok[:, :lag].all(1) & complete).sum(),
        "changed": {},
    }
    p = {}
    for k, a in raw.items():
        z = np.where(complete[:, None], a, np.nan)
        assert np.array_equal(np.isfinite(z).all(1), complete)
        control = hold if k == "latest" else periodic
        if k not in ("mean", "hold"):
            np.testing.assert_array_equal(a[:, 12:], control[:, 12:])
        support["changed"][k] = ((abs(control - z) > 1e-10) & complete[:, None]).sum()
        p[k] = z
    return p, support


def trace(v, j, mode, dest, selected):
    p, s = predict(v, j, mode, dest, selected)
    for i, jj in enumerate(j):
        stop = jj - int(mode in ("civil", "embargo"))
        prior = {
            k: np.where(np.arange(len(a)) <= stop, a, np.nan) for k, a in v.items()
        }
        repeated, _ = predict(prior, np.array([jj]), mode, dest, selected)
        for k in p:
            np.testing.assert_array_equal(p[k][i], repeated[k][0])
    return p, s
