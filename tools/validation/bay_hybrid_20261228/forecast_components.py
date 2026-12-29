"""Point reporting experiments. The delivered salt flux is never modified."""

import numpy as np
from change_skill import inputs, divide, get, save, HERE, CASES
from common_screen import screen

ARMS = ("untouched", "onlylevel", "onlyswing", "wholegain", "separate")


def coefficients(inputs):
    if not inputs:
        return [1.0, 1.0, 1.0]
    from scipy.optimize import minimize

    a, b = map(lambda x: np.sum(x, axis=0), zip(*inputs, strict=True))
    full = float(np.clip(b.sum() / a.sum(), 0.0, 1.0))
    result = minimize(
        lambda v: v @ a @ v - 2 * v @ b,
        np.ones(2),
        jac=lambda v: 2 * (a @ v - b),
        bounds=[(0.0, 1.0)] * 2,
        method="L-BFGS-B",
        tol=1.0e-12,
    )
    assert result.success
    return [full, *result.x.tolist()]


def block(x):
    u = divide(x, np.arange(len(x)) // 100)
    return np.column_stack((u, x - u))


def fit(pairs, target):
    good = np.isfinite(target)
    if good.sum() < 24:
        return None
    x, y = pairs[good], target[good, None]
    energy = np.mean(np.square(x.sum(1)))
    if energy <= 1.0e-12:
        return None
    # Under missing readings, orthogonality between components is lost.
    # Return the full least-squares matrix to preserve the cross term.
    return x.T @ x / energy / len(x), (x.T @ y).ravel() / energy / len(x)


def predict(y, hold, co):
    scale, mean, swing = co
    weights = dict(
        onlylevel=(1.0, 0.0),
        onlyswing=(0.0, 1.0),
        wholegain=(scale, scale),
        separate=(mean, swing),
    )
    out = {name: y.copy() for name in ARMS}
    for j, a in enumerate(hold):
        if 2 <= j < 10 or not np.isfinite(a):
            continue
        parts = block(y[:, j] - a)
        for name, w in weights.items():
            if w != (1.0, 1.0):
                out[name][:, j] = a + parts @ w
    for v in out.values():
        assert np.isfinite(v).all()
        np.testing.assert_array_equal(v[:, 2:10], y[:, 2:10])
    return out


def solve():
    rows = []
    ledger = {}
    last = None
    for c in CASES:
        t, issue, obs, hold, names = inputs(c)
        assert last is None or last < issue
        with get(c, "prior") as z:
            np.testing.assert_array_equal(t, z["t"])
            y = z["y"]
        co = coefficients(rows)
        trial = predict(y, hold, co)
        result = ledger[c] = dict(
            issue=issue, trained_to=last, records=len(rows), gains=co, arms={}
        )
        for name, array in trial.items():
            below = int((array < 0.0).sum())
            result["arms"][name] = dict(negative=below, minimum=float(array.min()))
            # Conductivity cannot be negative. A raw violation disqualifies
            # the alternative regardless of any scores after clipping.
            np.savez_compressed(
                HERE / (c + "-" + name + ".npz"), t=t, y=np.maximum(0.0, array)
            )
        for j, a in enumerate(hold):
            if 2 <= j < 10 or not np.isfinite(a):
                continue
            stats = fit(block(y[:, j] - a), obs[:, j] - a)
            if stats is not None:
                rows.append(stats)
        last = t[-1]
    save("components-fit.json", ledger)
    screen("components", ARMS)


if __name__ == "__main__":
    solve()
