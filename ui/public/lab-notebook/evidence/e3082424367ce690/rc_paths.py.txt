"""Compare physical water-age assumptions under identical initial states."""

import numpy as np
from bl_path import start_data
from cp_fit import ref
from forcing_source import DAY, normal
from hz_budget import CASES, start
from of_models import route

from rc_kernel import SHAPES, convolve, gain, remember, weights

PRIMARY = "replacement"


def solve(f, strict=False, scale=1.0, extra=False):
    (src, sink, rate), share, allowed = start_data(f, strict)
    q = rate * scale
    d = f["air"][:, 1:] - f["air"][:, :1]
    assert np.isfinite(d).all()
    for name in ("one", "two"):
        x, _z, e = start(src, sink, q, CASES[name])
        valid = (x.min(1) >= 0.5) & (x.max(1) <= 35) & (e >= 0) & (e <= 45)
        allowed &= valid[:, None]
    shape = SHAPES if extra else ("one", "two")
    c = {k: weights(q, k) for k in shape}
    details = {
        "launches": allowed[:, 0].sum(),
        "support": allowed.sum(),
        "age_gain": {},
    }
    for k, v in c.items():
        details["age_gain"][k] = {
            "steady": gain(q, k).mean(),
            "final": v.sum(1).mean(),
            "day1": v[:, 0].mean(),
        }

    def effect(input_series, geometry="two"):
        delta = convolve(c[geometry] - c["one"], input_series)
        result = np.where(allowed, share[:, None] * delta, 0.0)
        assert np.isfinite(result).all()
        return result

    cold = remember(d, q)
    out = {PRIMARY: effect(cold)}
    if extra:
        warm = -remember(-d, q)
        season = (normal(f["issue"] + 14 * DAY) - normal(f["issue"])) @ ref("main")[
            "air"
        ]
        out.update(
            full=effect(d),
            cold=effect(np.minimum(d, 0)),
            permanent=effect(remember(d, q * 0)),
            warm=effect(warm),
            balanced=effect((cold + warm) / 2),
            reheat=effect(np.where(d > 0, d, cold)),
            gradient=effect(cold) * (sink > src)[:, None],
            seasonal=effect(cold) * (season < 0)[:, None],
        )
        for tau in (1, 3, 7):
            out[f"days{tau}"] = effect(remember(d, np.full_like(q, 1 / tau)))
        for g in shape[2:]:
            out[g] = effect(cold, g)
            out[g + "_full"] = effect(d, g)
        out["reverse"] = -out[PRIMARY]
        out["reverse_plug"] = -out["plug"]
    return out, details


def predict(f):
    options, details = solve(f, extra=True)
    info = {"main": details}
    for key, scale in (
        ("volume80", 1 / 0.8),
        ("volume120", 1 / 1.2),
        ("out95", 0.95),
        ("out105", 1.05),
        ("strict", 1.0),
    ):
        path, d = solve(f, strict=key == "strict", scale=scale)
        info[key] = d
        options[key] = path[PRIMARY]
    info["changes"] = {
        k: {
            "n": (abs(v) > 1e-9).sum(),
            "max": abs(v).max(),
            "final_mean": v[:, -1].mean(),
            "final_max": abs(v[:, -1]).max(),
        }
        for k, v in options.items()
    }
    return {k: route(f, v, "half") for k, v in options.items()}, info
