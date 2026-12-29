"""Does a second heat store provide extra information?

The alternate state is a proxy, not a measured vertical profile or a map
of tidal exchanges. Fits use measured histories only in 2021 and 2022.
"""

from itertools import combinations

import numpy as np
from air_exchange import early, proxy
from heat_climate import background, daily

from archive_hw import BASE, DAY, LEAD, get, read, save, scenarios
from heat_age import D, apply, heat, lift, output, smooth

CLOCK = LEAD.reshape(14, 24)
METHODS = ("slow", "rapid", "within", "whole")


def curve(t, c):
    return background(t.ravel()) @ c.T


def init(x):
    models = read("climate-coefficients.json")
    curves = np.array([models[s].get("wave", [0.0] * 5) for s in x["names"]])
    t = x["clock"]
    w = t[:, None] + (np.arange(-13, 1) - 0.5) * DAY
    h = curve(w, curves).reshape(len(t), 14, -1).transpose(0, 2, 1)
    a = (
        curve(t[:, None] + (D - 0.5) * DAY, curves)
        .reshape(len(t), 14, -1)
        .transpose(0, 2, 1)
    )
    at = (
        curve(t[:, None] + LEAD * DAY, curves)
        .reshape(len(t), 14, 24, -1)
        .transpose(0, 3, 1, 2)
    )
    last = background(x["latest"].ravel()).reshape(*x["active"].shape, 5)
    origin = np.einsum("ijk,jk->ij", last, curves)
    base = x["cycles"] + at - origin[..., None, None]
    return x["history"] - h, a, base


def equilibrium(year, season, x):
    history, normal, _ = init(x)
    air = x["met"]
    rate = x["alpha"]
    lost = 0.5 * (1 - rate[None, :, None, None] ** CLOCK)
    z = smooth(air[:, 1:])[:, None, :]
    W = history[:, :, -1:]
    A = air[:, None, :1]
    eq = np.divide(1 - rate, x["gain"], out=np.zeros_like(rate), where=x["gain"] > 0)
    bases = {
        "water": W,
        "steady": W * eq[:, None],
        "transition": smooth(W + (A - W) * rate[:, None] ** D),
        "trajectory": smooth(x["ref"][..., 1].mean(-1) - normal),
    }
    for key, U in bases.items():
        corr = lost * heat(z - U, x)
        yield key, apply(x, corr)


def constrained(X, y):
    """Exact convex minimization over nonnegative coefficients with sum <= 1."""
    options = [np.zeros(3)]
    for n in range(1, 4):
        for ids in combinations(range(3), n):
            m = X[:, ids]
            z = np.linalg.lstsq(m, y, rcond=None)[0]
            if z.min() >= 0 and z.sum() <= 1:
                v = np.zeros(3)
                v[list(ids)] = z
                options.append(v)
            # Equality face, solve out the final coordinate.
            q = np.linalg.lstsq(m[:, :-1] - m[:, [-1]], y - m[:, -1], rcond=None)[0]
            q = np.r_[q, 1 - q.sum()]
            if q.min() >= 0:
                v = np.zeros(3)
                v[list(ids)] = q
                options.append(v)
    return min(options, key=lambda b: np.linalg.norm(y - X @ b))


def reserve(x, h, key):
    p = x["alpha"]
    if key in ("slow", "rapid"):
        n = 14 if key == "slow" else 3
        near = h[:, :, -n:]
        weight = p[:, None] ** np.arange(n - 1, -1, -1) if key == "slow" else np.ones(n)
        valid = np.isfinite(near)
        total = np.nansum(near * weight, axis=-1)
        denom = (valid * weight).sum(-1)
        return np.divide(
            total,
            denom,
            out=np.full_like(total, np.nan),
            where=(denom > 0) & (valid.sum(-1) >= (10 if n == 14 else n)),
        )
    out = np.full(h.shape[:2], np.nan)
    areas = [x["interior"], x["rivers"]] if key == "within" else [np.arange(len(p))]
    for ix in areas:
        available = ix[p[ix] > 0]
        for j in available:
            others = h[:, available[available != j], -1]
            keep = np.isfinite(others).sum(1) >= (3 if key == "within" else 6)
            if keep.any():
                out[keep, j] = np.nanmedian(others[keep], axis=1)
    return out


def train(x):
    names = x["names"]
    cov = read("climate-coefficients.json")
    air = read("air-history.json")
    norm = read("air-weights.json")
    rows = {k: {s: [] for s in names} for k in METHODS}
    for y in (2021, 2022):
        t = np.array(early(y))
        B = background(t - DAY / 2)
        A = np.array([proxy(i, air) for i in t]) - B @ norm["air"]
        with np.load(BASE / f"climate-{y}.npz") as measurements:
            temp = np.column_stack(
                [
                    daily(measurements[s], t) - B @ cov[s]["wave"]
                    if "wave" in cov[s]
                    else np.full(len(t), np.nan)
                    for s in names
                ]
            )
        h = np.lib.stride_tricks.sliding_window_view(temp, 14, axis=0)[:-1]
        for k in METHODS:
            other = reserve(x, h, k)
            for j, s in enumerate(names):
                Z = np.column_stack([h[:, j, -1], other[:, j], A[14:], temp[14:, j]])
                rows[k][s].append(Z[np.isfinite(Z).all(axis=1)])
    result = {"names": names.tolist()}
    for k, data in rows.items():
        fit = result[k] = {}
        for s, items in data.items():
            Z = np.vstack(items)
            if len(Z) < 150:
                fit[s] = None
                continue
            X, y = Z[:, :3], Z[:, 3]
            w = constrained(X, y)
            assert np.all(w >= 0) and w.sum() < 1 + 1e-10
            fit[s] = {
                "n": len(y),
                "weights": w.tolist(),
                "rmse": np.mean((y - X @ w) ** 2) ** 0.5,
            }
    save("stores-fitted.json", result)


def reservoirs(year, season, x):
    series, _, base = init(x)
    fitted = get("stores-fitted.json")
    names = x["names"]
    assert fitted["names"] == list(names)
    air = smooth(x["met"][:, 1:])
    control = x["ref"][..., 3]
    for name, key, fixed in (
        ("bed", "slow", False),
        ("still", "slow", True),
        ("shoal", "rapid", False),
        ("peer", "within", False),
        ("island", "within", True),
        ("exchange", "whole", False),
    ):
        params = fitted[key]
        a, b, c = np.array(
            [params[s]["weights"] if params[s] else np.zeros(3) for s in names]
        ).T
        start = series[:, :, -1]
        usable = x["active"] & np.isfinite(start) & ((a + b + c) > 0)
        pulse = np.zeros((*start.shape, 15))
        h = np.where(usable[:, :, None], series, np.nan)
        for j in range(14):
            if j == 0 or not fixed:
                slow = reserve(x, h, key)
            usable &= np.isfinite(slow)
            state = np.where(
                usable, a * h[:, :, -1] + b * slow + c * air[:, j, None], np.nan
            )
            pulse[:, :, j + 1] = state - start
            h = np.concatenate([h[:, :, 1:], state[:, :, None]], axis=2)
        proposed = 0.5 * (base + lift(pulse) + x["ref"][..., 1])
        yield name, np.where(usable[:, :, None, None], proposed, control)


if __name__ == "__main__":
    output("equilibrium", equilibrium)
    train(next(scenarios())[-1])
    output("reservoir", reservoirs)
