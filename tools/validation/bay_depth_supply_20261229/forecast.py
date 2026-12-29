"""Fixed correction hypotheses. Historical station estimates only, no feedback to hydraulics."""

import sys

import flushing
import numpy as np
from frozen import CUTS, guard, history, load_base, sealed
from launches import DATES, TRACE, content, read, save
from mechanism import alt, predict
from memory import half
from propagation import links

from reservoir import volume

CASES = {k: (v, 1.0) for k, v in CUTS.items()} | {"low": (0, 0.97), "high": (0, 1.03)}
TIME = 25.0


def percentiles(u):
    r = u[np.isfinite(u)]
    if len(r) < 75:
        return None
    return np.percentile(r, (10, 90))


def interpolate(source, v):
    return np.clip((source - v[0]) / (v[1] - v[0]), 0, 1)


def mix(x, w):
    return x[0] * (1 - w) + x[1] * w


def levels(v):
    earlier = percentiles(v[-200:-100])
    now = percentiles(v[-100:])
    if now is None:
        return None
    delta = np.zeros(2) if earlier is None else now - earlier
    return now, delta


def suitable(g):
    return g[1] - g[0] > max(5.0, 0.03 * g.mean())


def moving(fields, y, usable):
    original = fields["point"]
    out = {k: original.copy() for k in ("moving", "opposite", "uniform")}
    active = []
    for j in np.flatnonzero(usable):
        result = levels(y[:, j])
        if not result:
            continue
        latest, delta = result
        if not suitable(latest):
            continue
        active.append(int(j))
        slope = np.clip(delta, -np.ptp(latest), np.ptp(latest))
        weight = interpolate(original[:, j], latest)
        correction = mix(slope, weight)
        for name, z in (
            ("moving", correction),
            ("opposite", -correction),
            ("uniform", slope.mean()),
        ):
            out[name][:, j] = np.clip(original[:, j] + z, 1.0, 60000.0)
    return out, {"active": active}


def flow(form, values, rate, weight, atten, extra, clock, base, hours):
    # Volume fraction replaced in the whole measured branch, a deliberately
    # strong upper bound if the river anomaly divides over multiple routes.
    offset, _, _, _, means, _, _ = values
    treatments = (
        "pulse",
        "slow",
        "fast",
        "wrong",
        "through",
        "earlier",
        "arrival",
        "retained",
        "front",
    )
    work = {key: weight * offset for key in treatments}
    ledger = []
    rise = rate["change"]
    ahead = rate["early"]["net"]
    current = rate["recent"]["net"]
    for j in np.flatnonzero(extra):
        j = int(j)
        neighbor = form["reverse"][j]
        src = int(neighbor["donor"])
        reach = volume(j, src)
        contrast = means[j] - means[src]
        v = reach["volume"]
        ledger.append(
            {
                "index": j,
                "source": src,
                "shift": float(offset[j]),
                "gap": float(contrast),
                "fraction": float(extra[j]),
                "route": reach,
            }
        )
        if not v:
            continue
        travel = hours * 3600.0 / v
        positive = rise is not None and rise > 0
        if positive:
            change = contrast * (-np.expm1(-travel * rise))
            work["front"][:, j] -= change
        if offset[j] <= 0:
            continue
        for key, flux in [
            ("through", current),
            ("earlier", ahead),
            ("pulse", rise),
            ("wrong", None if rise is None else -rise),
        ]:
            if flux is not None and flux > 0:
                work[key][:, j] *= np.exp(-travel * flux)
        if ahead is not None and ahead > 0:
            work["arrival"][:, j] *= np.clip(2.0 - travel * ahead, 0, 1)
        if positive:
            work["slow"][:, j] *= np.exp(-0.5 * travel * rise)
            work["fast"][:, j] *= np.exp(-2.0 * travel * rise)
            retained = extra[j] * (1 - clock[:, j]) * offset[j]
            work["retained"][:, j] -= retained * (-np.expm1(-travel * rise))
    return {
        k: np.maximum(np.maximum(0.0, base + x) + atten, 0.0) for k, x in work.items()
    }, ledger


def adjust(t, y, targets, base, eligible, rate, nominal):
    h = np.arange(1, len(targets) + 1) * 0.25
    flushing.H = h
    groups, vals = links(t, y, base, eligible)
    clock, fades, edge, _ = flushing.clocks(t, y, groups, vals)
    weight = fades["internal"] + (1 - clock) * edge
    harmonic = half(t, targets, y, base, eligible)
    offset = vals[0]
    raw = weight * offset
    product = harmonic.copy()
    out = {
        "main": np.maximum(0.0, np.maximum(0.0, base + raw) + harmonic),
        "fade": np.maximum(0.0, base + clock * offset),
        "half": np.maximum(0.0, np.maximum(0.0, base + clock * offset) + harmonic),
    }
    q, details = flow(groups, vals, rate, weight, harmonic, edge, clock, base, h)
    out.update(q)
    arms = (
        "split",
        "split5",
        "splitDay",
        "splitNoTide",
        "splitUniform",
        "splitShrink",
        "splitOpposite",
        "splitDiverge",
    )
    shifts = {name: raw.copy() for name in arms}
    metadata = {}
    for j in np.flatnonzero(eligible):
        j = int(j)
        if nominal:
            a = alt(t[1:], y[1:, j])
            b = alt(targets, base[:, j])
            if not a["rank"] and not b["rank"]:
                product[:, j] = 0.5 * (
                    predict(targets, a)["product"] - predict(targets, b)["product"]
                )
        measured = levels(y[:, j])
        if measured is None:
            continue
        recent, delta = measured
        model = percentiles(base[:100, j])
        if not suitable(model):
            continue
        fraction = interpolate(base[:, j], model)
        error = recent - model

        def bounded(diff, error=error):
            return np.sign(error) * np.clip(
                abs(error) + np.sign(error) * diff, 0, abs(error)
            )

        local = mix(error, fraction)
        gain = weight[:, j]
        for name in ("split", "splitNoTide"):
            shifts[name][:, j] = gain * local
        shifts["splitDay"][:, j] = np.exp(-h / TIME) * local
        shifts["split5"][:, j] = clock[:, j] * local
        shifts["splitUniform"][:, j] = gain * error.mean()
        shifts["splitShrink"][:, j] = gain * mix(bounded(delta), fraction)
        shifts["splitOpposite"][:, j] = gain * mix(bounded(-delta), fraction)
        shifts["splitDiverge"][:, j] = gain * mix(
            bounded(delta) if delta.prod() < 0 else error, fraction
        )
        metadata[j] = {
            "gap": error.tolist(),
            "change": delta.tolist(),
            "initial": float(offset[j]),
            "range": float(np.ptp(model)),
        }
    for name, add in shifts.items():
        phase = 0.0 if name == "splitNoTide" else harmonic
        out[name] = np.maximum(0.0, np.maximum(0.0, base + add) + phase)
    if nominal:
        out["product"] = np.maximum(0.0, np.maximum(0.0, base + raw) + product)
    assert all(
        v.shape == base.shape and np.isfinite(v).all() and v.min() >= 0
        for v in out.values()
    )
    return out, {"edges": details, "port": metadata.get(5), "active": list(metadata)}


def generate(mode):
    assert mode in ("gauge", "hydraulic")
    receipt = read("launches.json")
    meter = read("meter.json")["cases"]
    pred = mode == "hydraulic"
    if pred:
        control = read("hydro.json")["cases"]
        rates = read("discharge.json")["history"]
    # The C37 local guard uses the meter filename, so keep its output in
    # trace until the end. The hydraulic guard permits only model and geometry.
    denied = guard(mode if pred else "meter", receipt)
    results = {}
    for c in DATES:
        r = receipt["receipts"][c]
        cases = CASES if pred else {k: CASES[k] for k in CUTS}
        results[c] = {}
        for case, (n, scale) in cases.items():
            cut = case if case in CUTS else "nominal"
            t, y, targets = history(c, r, n)
            prior = meter[c][cut]
            assert prior["train"] == content({"t": t, "y": y}) and prior["end"] == t[-1]
            mask = prior["metadata"]["eligible"]
            if pred:
                rateset = rates[c][cut]["clear"]
                assert rateset["recent"]["through"] == t[-1] < targets[0]
                fields, info = adjust(
                    t,
                    y * scale,
                    targets,
                    load_base(c, r),
                    mask,
                    rateset,
                    case == "nominal",
                )
                ref = sealed("hydro", c, cut, control[c][cut])
                if scale == 1.0:
                    for key in ("main", "fade"):
                        np.testing.assert_allclose(
                            fields[key], ref[key], rtol=1.0e-9, atol=1.0e-6
                        )
            else:
                fields, info = moving(sealed("meter", c, cut, prior), y, mask)
            fields["utc"] = targets
            np.savez(TRACE / f"{mode}-{c}-{case}.npz", **fields)
            results[c][case] = {
                "sha": content(fields),
                "end": int(t[-1]),
                "scale": scale,
                "metadata": info,
            }
    import json

    obj = {"denied": denied, "forecasts": results}
    if pred:
        save(mode, obj)
    else:
        (TRACE / "gauge.json").write_text(
            json.dumps(obj, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    generate(sys.argv[1])
