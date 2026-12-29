"""Pre-specified local storage and nonlinear wave alternatives. Development only."""

import numpy as np
from admittance import astronomy, response
from flushing import clocks
from memory import half
from partition import H
from propagation import links

from frozen import guard, history, load_base
from launches import DEV, TRACE, content, read, save


def alt(t, x):
    use = np.isfinite(x)
    components = response(t, x)
    tide = astronomy(t)
    duration = (t - t[-1]) / 86400.0
    w = tide * components
    following = astronomy(t[0] + 900 * np.arange(-288, len(t)))
    series = (following @ components).real
    # Fill/drain relaxation on the fitted oscillation. The 3-day spin-up
    # contains no additional measurements.
    state = np.empty(len(series))
    state[0] = series[0]
    for i in range(1, len(series)):
        tau = 12.420601 / (8 if series[i] > state[i - 1] else 4)
        state[i] = state[i - 1] + (series[i] - state[i - 1]) * (-np.expm1(-0.25 / tau))

    def regress(cols):
        a = np.column_stack([np.ones(len(t)), duration, cols])
        coef, _, rank, _ = np.linalg.lstsq(a[use], x[use], rcond=None)
        return coef[2:], int(a.shape[1] - rank)

    # Keep the physical product shapes while scaling to unit RMS before fitting.
    scale = np.maximum(np.abs(components), 1.0e-9)
    q = w / scale
    z = np.column_stack([tide, q[:, 0] * q[:, 1], q[:, 1] ** 2])
    b, rank = regress(np.column_stack([z.real, z.imag]))
    c, weak = regress(np.column_stack([tide.real, tide.imag, state[288:]]))
    return {
        "base": components,
        "product": b[:4] - 1j * b[4:],
        "norm": components / scale,
        "bank": c[:2] - 1j * c[2:4],
        "efficiency": c[4],
        "rank": rank,
        "weak": weak,
    }


def predict(t, d):
    tide = astronomy(t)
    ext = astronomy(t[0] + 900 * np.arange(-288, len(t)))
    v = (ext @ d["base"]).real
    filled = np.empty_like(v)
    filled[0] = v[0]
    for i in range(1, len(v)):
        tau = 12.420601 / (8 if v[i] > filled[i - 1] else 4)
        filled[i] = filled[i - 1] + (v[i] - filled[i - 1]) * (-np.expm1(-0.25 / tau))
    q = tide * d["norm"]
    z = np.column_stack([tide, q[:, 0] * q[:, 1], q[:, 1] ** 2])
    return {
        "product": (z @ d["product"]).real,
        "bank": (tide @ d["bank"]).real + d["efficiency"] * filled[288:],
        "semi": (tide[:, 1] * d["base"][1]).real,
    }


def run(t, y, target, base, eligible):
    groups, values = links(t, y, base, eligible)
    q, fades, edge, signals = clocks(t, y, groups, values)
    gain = fades["internal"] + (1.0 - q) * edge
    assert gain.min() >= 0 and gain.max() <= 1.0 + 1.0e-12
    initial, _, common = values[:3]
    old = base + gain * initial
    correction = half(t, target, y, base, eligible)
    changes = {tag: correction.copy() for tag in ("product", "bank", "semi")}
    losses = []
    for j in np.flatnonzero(eligible):
        a = alt(t[1:], y[1:, j])
        b = alt(target, base[:, j])
        mse = predict(target, a)
        sim = predict(target, b)
        for tag, x in changes.items():
            weak = (tag == "product" and (a["rank"] or b["rank"])) or (
                tag == "bank" and (a["weak"] or b["weak"])
            )
            if weak:
                losses.append([int(j), tag])
                continue
            x[:, j] = 0.5 * (mse[tag] - sim[tag])

    def field(level, phase=correction):
        return np.maximum(0.0, np.maximum(level, 0.0) + phase)

    out = {
        "control": field(old),
        "no_phase": field(old, np.zeros_like(old)),
        "common": field(base + gain * common),
        "no_shift": field(base),
        "raw": base,
    }
    out.update({k: field(old, p) for k, p in changes.items()})
    for key, period in (("short", 12.420601), ("day", 24.841202)):
        decay = np.minimum(gain, np.exp(-H[:, None] / period))
        transient = base + gain * common + decay * (initial - common)
        out[key] = field(transient)
        out[key + "_edge"] = field(np.where(edge > 0.0, old, transient))
        for arm in ("product", "bank"):
            out[key + "_" + arm] = field(transient, changes[arm])
    assert all(np.isfinite(x).all() and x.shape == base.shape for x in out.values())
    return out, {
        "active": sum(eligible),
        "signals": signals,
        "rank_fallbacks": losses,
        "common_count": int(sum(common != 0)),
        "clips": {tag: int((x == 0).sum()) for tag, x in out.items()},
    }


def main():
    receipt = read("launches.json")
    guard("mechanism", receipt)
    masks = read("meter.json")
    record = {}
    for c in DEV:
        data = receipt["receipts"][c]
        t, y, target = history(c, data, 0)
        eligible = masks["cases"][c]["nominal"]["metadata"]["eligible"]
        fields, info = run(t, y, target, load_base(c, data), eligible)
        np.savez(TRACE / ("alternative-" + c + ".npz"), **fields)
        record[c] = {
            "checks": info,
            "train": data["train"],
            "predictions": content(fields),
        }
    save("mechanism", record)


if __name__ == "__main__":
    main()
