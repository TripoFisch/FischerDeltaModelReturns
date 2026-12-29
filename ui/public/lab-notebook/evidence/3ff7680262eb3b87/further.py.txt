"""Single and paired tidal products plus stable-end and hourly-support alternatives."""

import flushing
import numpy as np
from admittance import astronomy, response
from frozen import guard, history, load_base
from launches import DATES, TRACE, content, read, save

from forecast import CASES, CUTS, half, levels, links, percentiles, suitable
from hourly import transform


def products(t, y, future):
    comp = response(t, y)
    norm = comp / np.maximum(abs(comp), 1.0e-9)
    tx = astronomy(t)
    q = tx * norm
    fx = astronomy(future)
    w = fx * norm
    outputs = {}
    for k, n in (("product", 2), ("cross", 0), ("square", 1)):
        extras = [q[:, 0] * q[:, 1], q[:, 1] ** 2]
        add = [w[:, 0] * w[:, 1], w[:, 1] ** 2]
        if n < 2:
            extras = [extras[n]]
            add = [add[n]]
        s = np.column_stack([tx, *extras])
        p = np.column_stack([fx, *add])
        basis = np.column_stack(
            [np.ones(len(t)), (t - t[-1]) / 86400.0, s.real, s.imag]
        )
        ok = np.isfinite(y)
        b, _, rank, _ = np.linalg.lstsq(basis[ok], y[ok], rcond=None)
        assert rank == basis.shape[1]
        m = p.shape[1]
        outputs[k] = (p @ (b[2 : 2 + m] - 1j * b[2 + m :])).real
    return outputs


def estimate(t, y, target, base, usable, prior, earlier, nominal):
    h = (target - target[0]) / 3600.0 + 0.25
    flushing.H = h
    info, values = links(t, y, base, usable)
    shift, _frac, common, ok, _means, _, _ = values
    clock, fades, edge, _ = flushing.clocks(t, y, info, values)
    regular = fades["internal"]
    head = (1.0 - clock) * edge
    origin = regular * shift + head * shift
    phase = half(t, target, y, base, usable)

    def combine(level, tide):
        return np.maximum(0.0, np.maximum(0.0, base + level) + tide)

    reference = combine(origin, phase)
    np.testing.assert_allclose(reference, prior["main"], atol=1.0e-6)
    adjustments = {k: phase.copy() for k in ("product", "square", "cross")}
    midpoint = shift.copy()
    middle = shift.copy()
    for j in np.flatnonzero(usable):
        a = products(t[1:], y[1:, j], target)
        b = products(target, base[:, j], target)
        for tag, field in adjustments.items():
            field[:, j] = 0.5 * (a[tag] - b[tag])
        if not ok[j]:
            continue
        recent = levels(y[:, j])
        model = percentiles(base[:100, j])
        if recent and suitable(model):
            midpoint[j] = float(np.mean(recent[0] - model))
        good = np.isfinite(y[-100:, j]) & (y[-100:, j] >= 0)
        if good.sum() >= 75:
            middle[j] = np.median(y[-100:, j][good] - base[:100, j][good])
    enhanced = adjustments["product"]
    out = {k: combine(origin, u) for k, u in adjustments.items()}
    if nominal:
        np.testing.assert_allclose(out["product"], prior["product"], atol=0.00001)
    # Preserve ordinary fading on nonterminal sites. Alter only the memory
    # beyond fading for the three-cycle and equal-retention comparisons.
    out.update(
        travel=reference,
        productFade=combine(clock * shift, enhanced),
        midpoint=combine((regular + head) * midpoint, enhanced),
        medians=combine((regular + head) * middle, enhanced),
        supported=combine(regular * shift + head * common, enhanced),
        equal=combine(regular * shift + (1 - clock) * (edge > 0) * shift, enhanced),
    )
    report = {
        "port": {
            "common": float(common[5]),
            "offset": float(shift[5]),
            "saline": float(edge[5]),
            "midpoint": float(midpoint[5]),
            "median": float(middle[5]),
        }
    }
    if nominal:
        extra, record = transform(
            t, y, target, base, usable, info, values, phase, earlier, reference
        )
        np.testing.assert_allclose(prior["earlier"], extra["earlier"], atol=0.00001)
        out.update(extra)
        report["hourly"] = record
    return out, report


def main():
    flow = read("discharge.json")["history"]
    launch = read("launches.json")
    earlier = read("hydraulic.json")["forecasts"]
    m = read("meter.json")["cases"]
    denied = guard("further", launch)
    reports = {}
    for c in DATES:
        reports[c] = {}
        for k, (lag, scale) in CASES.items():
            cut = k if k in CUTS else "nominal"
            row = launch["receipts"][c]
            t, y, target = history(c, row, lag)
            expected = earlier[c][k]
            assert t[-1] == expected["end"] and expected["scale"] == scale
            with np.load(TRACE / f"hydraulic-{c}-{k}.npz") as z:
                prior = dict(z)
            assert content(prior) == expected["sha"]
            rate = flow[c][cut]["clear"]["early"]
            assert rate["through"] < t[-1]
            fields, info = estimate(
                t,
                y * scale,
                target,
                load_base(c, row),
                m[c][cut]["metadata"]["eligible"],
                prior,
                rate["net"],
                k == "nominal",
            )
            assert all(
                v.shape == (len(target), 43) and np.isfinite(v).all() and v.min() >= 0
                for v in fields.values()
            )
            fields["utc"] = target
            np.savez(TRACE / f"further-{c}-{k}.npz", **fields)
            reports[c][k] = {
                "sha": content(fields),
                "summary": info,
                "cutoff": int(t[-1]),
            }
    save("further", {"denied": denied, "records": reports})


if __name__ == "__main__":
    main()
