"""Test only the earlier three clocks for a nonstationary salt front at issue."""

import numpy as np
from admittance import astronomy
from flushing import clocks
from memory import half
from partition import H
from propagation import links

from frozen import guard, history, load_base
from launches import DEV, TRACE, content, read, save
from mechanism import alt, predict


def common(a, b):
    return np.sign(a) * min(abs(a), abs(b)) if a * b > 0 else 0.0


def mean(v):
    return np.nanmean(v) if np.isfinite(v).sum() >= 75 else None


def line(t, z, mask=None):
    valid = np.isfinite(z)
    if mask is not None:
        valid &= mask
    x = np.column_stack([np.ones(len(t)), t / 86400.0])
    assert valid.sum() >= 24
    return np.linalg.lstsq(x[valid], z[valid], rcond=None)[0]


def transition(t, y, target, base, eligible):
    groups, values = links(t, y, base, eligible)
    q, fades, edge, _info = clocks(t, y, groups, values)
    gain = fades["internal"] + (1.0 - q) * edge
    initial = values[0]
    effect = half(t, target, y, base, eligible)
    shorter = gain.copy()
    interior = np.array(
        [j in groups["saline"] and j in groups["reverse"] for j in range(43)]
    )
    tags = [
        "daily",
        "weekly",
        "agree",
        "meet",
        "end",
        "range",
        "range_inside",
        "coherence",
    ]
    shifts = {key: initial.copy() for key in tags}
    notes = {}
    for j in np.flatnonzero(eligible):
        v = y[1:, j]
        p = t[1:]
        ahead = base[:, j]
        source = alt(p, v)
        model = alt(target, ahead)
        earlier = predict(p, source)["product"]
        after = predict(target, model)["product"]
        if not source["rank"] and not model["rank"]:
            effect[:, j] = 0.5 * (predict(target, source)["product"] - after)
        if not values[3][j]:
            continue
        if interior[j]:
            tau = min(groups[g][j]["delays"]["internal"] for g in ("saline", "reverse"))
            shorter[:, j] = np.exp(-H / tau)
        b = initial[j]
        n = mean(v[-100:])
        prev = mean(v[-200:-100])
        daily = n - prev if n is not None and prev is not None else 0.0
        _linear, rate = line(p - t[-1], v - (astronomy(p) @ source["base"]).real)
        weekly = rate * 25.0 / 24.0
        for key, g in (
            ("daily", daily),
            ("weekly", weekly),
            ("agree", common(daily, weekly)),
        ):
            shifts[key][j] = common(b, b + g)
        observed = v - earlier
        model = ahead - after
        prior, trend = line(p - t[-1], observed)
        future, slope = line(target[:672] - t[-1], model[:672])
        start = prior - future
        shifts["meet"][j] = common(b, start)
        last, _ = line(p[-100:] - t[-1], observed[-100:])
        first, _ = line(target[:100] - t[-1], model[:100])
        shifts["end"][j] = common(b, last - first)
        limits = [np.nanmin(v[-100:]), np.nanmax(v[-100:])]
        partial = np.mean(np.clip(ahead[:100], *limits) - ahead[:100])
        shifts["range"][j] = common(b, partial)
        if interior[j]:
            shifts["range_inside"][j] = common(b, partial)
        analog = predict(target, source)["product"]
        amp = max(np.std(analog), np.std(after))
        if amp > 0 and min(np.std(analog), np.std(after)) > 0:
            ratio = min(np.std(analog), np.std(after)) / amp
            rho = np.corrcoef(analog, after)[0, 1]
            shifts["coherence"][j] = b * ratio * max(0.0, rho)
        notes[str(j)] = {
            "index": int(j),
            "original": float(b),
            "daily": float(daily),
            "weekly": float(weekly),
            "meet": float(start),
            "end": float(last - first),
            "range": float(partial),
            "inside": bool(interior[j]),
            "previous_per_day": float(trend),
            "modeled_per_day": float(slope),
        }

    def field(offset, rate=gain):
        return np.maximum(0.0, np.maximum(0.0, base + rate * offset) + effect)

    fields = {key: field(value) for key, value in shifts.items()}
    fields.update(shorter=field(initial, shorter), product=field(initial))
    for key, val in shifts.items():
        assert np.all(val * initial >= 0) and np.all(abs(val) <= abs(initial) + 1.0e-6)
    return fields, notes


def main():
    receipt = read("launches.json")
    guard("transition", receipt)
    masks = read("meter.json")
    record = {}
    for c in DEV:
        data = receipt["receipts"][c]
        t, y, target = history(c, data, 0)
        eligible = masks["cases"][c]["nominal"]["metadata"]["eligible"]
        fields, info = transition(t, y, target, load_base(c, data), eligible)
        with np.load(TRACE / ("alternative-" + c + ".npz")) as ref:
            np.testing.assert_allclose(fields["product"], ref["product"], atol=0.0001)
        np.savez(TRACE / ("transition-" + c + ".npz"), **fields)
        record[c] = {
            "fits": info,
            "train": data["train"],
            "predictions": content(fields),
        }
    save("transition", record)


if __name__ == "__main__":
    main()
