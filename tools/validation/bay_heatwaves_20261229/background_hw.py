"""Starting thermal anomalies and convergence of issued forecasts."""

import numpy as np

from archive_hw import DAY, inputs
from corrections import adjusted, repeated, taper
from heat_age import apply, lift, output, smooth
from stores import CLOCK, init


def middle(x):
    for name, forecast in repeated(None, None, x):
        if name == "middle":
            return forecast
    raise AssertionError("missing base")


def center(x):
    history = init(x)[0]
    eligible = (np.isfinite(history).sum(2) >= 10) & x["active"]
    z = np.full(eligible.shape, np.nan)
    if eligible.any():
        z[eligible] = np.nanmedian(history[eligible], axis=1)
    return z, history[:, :, -1]


def agree(u, v):
    return np.where(u * v > 0, np.sign(u) * np.minimum(abs(u), abs(v)), 0.0)


def peers(z, x, both=False):
    out = np.full_like(z, np.nan)
    areas = [np.arange(z.shape[1])] if both else [x["interior"], x["rivers"]]
    for g in areas:
        for j in g:
            others = z[:, g[g != j]]
            enough = np.isfinite(others).sum(1) >= (6 if both else 3)
            if enough.any():
                out[enough, j] = np.nanmedian(others[enough], axis=1)
    return out


def base_rates(x):
    c = inputs()
    r, f = np.array(
        [
            (c[s][0].daily_retention, c[s][0].confidence) if c[s][0] else (0.0, 0.0)
            for s in x["names"]
        ]
    ).T
    age = (x["clock"][:, None] - x["latest"]) / DAY
    return r, f, np.where(x["active"], age, 0.0)


def response(x):
    r, f, age = base_rates(x)
    lead = CLOCK + age[..., None, None]
    beta = taper(x)
    return (1 - beta) * f[:, None, None] * (1 - r[:, None, None] ** lead) + beta * (
        1 - x["alpha"][:, None, None] ** lead
    )


def climate(year, season, x):
    ref = middle(x)
    z, w = center(x)
    k = x["gain"] / (1 - x["alpha"])
    assert np.all((0 <= k) & (k <= 1 + 1e-9))
    influence = response(x)
    for name, bg in (
        ("departure", z),
        ("unbalanced", (1 - k) * z),
        ("persistent", agree(z, w)),
    ):
        yield name, ref + influence * np.nan_to_num(bg)[:, :, None, None]


def supply(year, season, x):
    ref = middle(x)
    z, _w = center(x)
    g = peers(z, x)
    others = peers(z, x, True)
    influence = response(x)
    for name, bg in (
        ("community", g),
        ("combined", others),
        ("agreement", agree(z, g)),
    ):
        increment = influence * np.nan_to_num(bg)[:, :, None, None]
        yield name, ref + np.where(x["active"][:, :, None, None], increment, 0.0)


def recharge(bg, p, age):
    out = np.empty((*age.shape, 15))
    out[:, :, 0] = (1 - p**age) * bg[:, :, 0]
    for i in range(14):
        out[:, :, i + 1] = p * out[:, :, i] + (1 - p) * bg[:, :, i]
    return lift(out)


def reconcile(year, season, x):
    ref = middle(x)
    r, f, age = base_rates(x)
    beta = taper(x)
    z, _w = center(x)
    q = x["met"][:, 1:]
    k = x["gain"] / (1 - x["alpha"])
    inputs = smooth(q)[:, None, :]
    sustained = np.stack([np.median(q[:, : j + 1], axis=1) for j in range(14)], axis=1)[
        :, None, :
    ]
    for name, evidence in (
        ("forcing", inputs),
        ("equivalent", k[:, None] * inputs),
        ("sustained", sustained),
    ):
        bg = agree(z[:, :, None], evidence)
        a = recharge(bg, r, age)
        b = recharge(bg, x["alpha"], age)
        yield name, ref + (1 - beta) * f[:, None, None] * a + beta * b


def front(year, season, x):
    air = x["met"][:, 1:]
    newer = air[2:, :12] - air[1:-1, 1:13]
    older = air[1:-1, 1:13] - air[:-2, 2:14]
    for name, step in (
        ("run", agree(newer, older)),
        ("slope", 0.25 * (newer + older)),
        ("reversal", np.where(newer * older < 0, -0.5 * newer, 0.0)),
    ):
        z = np.zeros_like(air)
        z[2:, :12] = step
        yield name, apply(x, adjusted(x, z)[1])


if __name__ == "__main__":
    for f in (climate, supply, reconcile, front):
        output(f.__name__, f)
