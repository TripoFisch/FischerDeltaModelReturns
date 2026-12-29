"""Analytic conservation, causality and comparison to the prior time steps."""

import numpy as np
from hz_budget import CASES, integrate, start

from rc_kernel import SHAPES, convolve, gain, remember, weights
from rc_paths import PRIMARY, predict
from rc_source import check, save


def synthetic():
    q = np.array([0.01, 0.05, 0.25, 0.5, 1.0, 2.0, 5.0])
    records = {}
    pattern = np.array(
        [0.0, 0.0, -3.0, 2.0, 4.0, 0.0, -7.0, 1.0, -2.0, 1.0, 1.0, 1.0, 1.0, 0.0]
    )
    d = np.broadcast_to(pattern, (len(q), 14))
    for name in SHAPES:
        c = weights(q, name, 512)
        residual = abs(c.sum(1) - gain(q, name))
        assert residual.max() < 1e-11
        response = convolve(c[:, :14], d)
        assert (response[:, :2] == 0).all()
        assert (abs(response).max(1) <= abs(d).max() * gain(q, name) + 1e-10).all()
        records[name] = {"max_gain_error": residual.max(), "gain": c.sum(1)}
        if name in ("one", "two"):
            # Uniform initial temperature and inflow isolate one atmospheric input.
            t = np.full_like(q, 15.0)
            x, z, e = start(t, t, q, CASES[name])
            previous = 1e3
            for n in (8, 32, 128):
                out, budget, limit = integrate(
                    (x, z),
                    np.broadcast_to(q[:, None], d.shape),
                    t,
                    e[:, None] + d,
                    CASES[name],
                    substeps=n,
                )
                error = abs(out - t[:, None] - response).max()
                assert error < previous * 0.4
                records[name][str(n)] = {
                    "maximum": error,
                    "budget": budget,
                    "limit": limit,
                }
                previous = error
    m = remember(d, q)
    np.testing.assert_array_equal(remember(d, 0 * q), np.minimum.accumulate(d, axis=1))
    np.testing.assert_allclose(m[:, 7], -7 * np.exp(-q), rtol=0, atol=1e-11)
    np.testing.assert_array_equal(m[:, :3], d[:, :3])
    t = np.full(len(q), 17.0)
    f = {k: t for k in ("TFB20", "ORF20", "ORF25", "FTA", "FRA")}
    f.update(
        TAB272=2 * t,
        TAB15=2 * t * 86400 / q,
        checked_total=t * 4,
        total=np.full_like(d, 68.0),
        branch=np.full((len(q), 3, 14), 17.0),
        riffle=np.full_like(d, 17.0),
        air=np.full((len(q), 15), 17.0),
        issue=np.arange(len(q)) * 86400 + 1682928000,
    )
    still, report = predict(f)
    assert report["main"]["support"] == d.size
    for v in still.values():
        np.testing.assert_array_equal(v, f["branch"])
    varying = f | {"air": 17.0 + np.pad(d, ((0, 0), (1, 0)))}
    failed, _ = predict(varying | {"TAB272": t * 0})
    for v in failed.values():
        np.testing.assert_array_equal(v, f["branch"])
    moved, _ = predict(varying)
    for k, v in ((PRIMARY, "reverse"), ("plug", "reverse_plug")):
        assert abs(moved[k] - f["branch"]).max() > 0.01
        np.testing.assert_allclose(
            moved[k] + moved[v], 2 * f["branch"], atol=1e-10, rtol=0
        )
    return {
        "rate_per_day": q,
        "responses": records,
        "candidates": len(still),
        "causality": True,
        "unsupported_fallback": True,
        "reversal": True,
    }


if __name__ == "__main__":
    check("pre")
    save("synthetic", synthetic())
