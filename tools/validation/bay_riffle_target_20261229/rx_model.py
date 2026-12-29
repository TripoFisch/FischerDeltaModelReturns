"""Separate the hatchery measurement from downstream thermal transport."""

import numpy as np
from rr_energy import exposed
from rr_model import expect

from rx_schedule import alternatives
from rx_source import RR, read


def lag(delta, days):
    carry = np.zeros(len(delta))
    k = -np.expm1(-1.0 / days)
    out = []
    for v in delta.T:
        carry = carry + k * (v - carry)
        out.append(carry)
    return np.stack(out, axis=1)


def forecast(y, x):
    previous = read("forecast", RR)
    assert previous["year"] == 2023
    terms, counts = expect(x, previous["parameters"])
    keep = {k: terms[k] for k in ("hold", "mean", "clear")}
    h = x["history"][:, -1]
    q = h[:, 2] + h[:, 3]
    inlet = h[:, 1]
    mask = np.isfinite(q + inlet) & (q > 0) & (h[:, 2] >= 0) & (h[:, 3] >= 0)
    flow = np.where(mask, q, 1.0)
    attenuation = 1 - exposed(flow)
    share = np.where(mask, h[:, 3] / flow, 0.0)
    off = alternatives(y, x)
    upstream = {"fixed": np.broadcast_to(inlet[:, None], keep["clear"].shape)}
    for key, d in off.items():
        upstream[key] = upstream["fixed"] + d
    off.update(
        hatchery=share[:, None] * off["step"],
        delay=lag(off["step"], 1.0),
        slow=lag(off["step"], 3.0),
    )
    for key, d in off.items():
        delta = np.where(mask[:, None], attenuation[:, None] * d, 0.0)
        keep[key] = keep["clear"] + delta
        np.testing.assert_array_equal(
            np.isfinite(keep[key]), np.isfinite(keep["clear"])
        )
    for v in keep.values():
        present = v[np.isfinite(v)]
        assert present.min() > 0.5 and present.max() < 35
    np.testing.assert_allclose(
        keep["step"] + keep["reverse"], 2 * keep["clear"], rtol=0, atol=1e-10
    )
    return (
        keep,
        upstream,
        counts
        | {
            "available": (mask & x["valid"]).sum(),
            "hatchery_share": np.quantile(share[mask], [0.1, 0.5, 0.9]),
            "retained": np.quantile(attenuation[mask], [0.1, 0.5, 0.9]),
        },
    )
