"""Use observed prior tidal variance to infer what fraction of a shift persists."""

import numpy as np

from admittance import astronomy, response
from partition import H, fading, freeze, previous


def adjustments(t, y, base, eligible):
    first, ok = fading(y, base)
    active = ok & np.asarray(eligible)
    retained = np.zeros(43)
    variance = np.zeros(43)
    fit = astronomy(t[1:])
    for j in np.flatnonzero(active):
        x = y[1:, j]
        valid = np.isfinite(x)
        z = x[valid]
        error = max(5.0, 0.03 * z.mean())
        a = fit[valid]
        basis = np.column_stack([np.ones(len(z)), a.real, a.imag])
        coeff = np.linalg.lstsq(basis, z, rcond=None)[0]
        variance[j] = np.var(basis @ coeff) / (np.var(z) + error**2)
        blocks = []
        for cycle in range(3):
            end = len(y) - cycle * 100
            v = y[end - 100 : end, j]
            mask = np.isfinite(v) & (v >= 0)
            if mask.sum() < 75:
                break
            shift = np.mean(v[mask] - base[:100, j][mask])
            threshold = max(5.0, 0.03 * np.mean(v[mask]))
            blocks.append(np.sign(shift) * max(0.0, abs(shift) - threshold))
        if len(blocks) == 3:
            retained[j] = max(0.0, min(blocks)) + min(0.0, max(blocks))
    assert np.all((variance >= 0) & (variance <= 1))
    assert np.all(abs(retained) <= abs(first) + 1.0e-5)
    return first, variance, retained, active


def half(t, target, y, base, active):
    coef = np.zeros((2, len(active)), complex)
    for j in np.flatnonzero(active):
        coef[:, j] = 0.5 * (response(t[1:], y[1:, j]) - response(target, base[:, j]))
    return (astronomy(target) @ coef).real


def run(c, t, y, names, base, eligible):
    old = previous("partition", c)
    admit = previous("admittance", c)
    delta, weight, common, use = adjustments(t, y, base, eligible)
    q = np.exp(-H[:, None] / 120.0)
    change = half(t, t[-1] + H * 3600.0, y, base, use)
    np.testing.assert_allclose(
        np.maximum(0.0, old["fade"][:, use] + change[:, use]),
        admit["fade_between"][:, use],
        rtol=1.0e-7,
        atol=1.0e-5,
    )
    out = {"half": admit["fade_between"]}
    for tag, amount in {
        "coherent": weight * delta,
        "square": weight**2 * delta,
        "root": np.sqrt(weight) * delta,
        "reverse": use * (1.0 - weight) * delta,
        "shared": common,
        "combined": common * weight,
    }.items():
        field = np.maximum(0.0, base + q * delta + (1.0 - q) * amount)
        out[tag] = field
        out[tag + "_half"] = np.maximum(0.0, field + change)
    info = {
        "updated": int(sum(use)),
        "weight": weight.tolist(),
        "retained": np.divide(
            common, delta, out=np.zeros(43), where=delta != 0.0
        ).tolist(),
        "supported": use.tolist(),
    }
    return out, info


if __name__ == "__main__":
    freeze("memory", run)
