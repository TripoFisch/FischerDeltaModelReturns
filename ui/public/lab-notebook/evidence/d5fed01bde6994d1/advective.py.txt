"""Reconstruct point trajectories using the moving-water heat response."""

import numpy as np
from campaign import LAYOUT, LOCAL, TARGETS, read, report
from clockgrid import donor_inputs, local_state
from heatimpulse import evolve, response
from networklag import setup, transferred
from run_weather import digest
from thermfront import centre

CASES = ("pulse", "swing", "change")
METHODS = (
    "channel",
    "damped",
    "hold4",
    "local4",
    *[k + str(h) for h in (0, 4) for k in ("original", *CASES)],
)


def observed_response(d, x, meta):
    predicted = {}
    info = {}
    for k in ("all", "hot", "cold"):
        root = LOCAL / "forcing" / k
        stem = root / d
        p = read(stem.with_name(d + "-receipt.json"))
        arr = root / (d + "-all.npz")
        assert digest(arr) == p["columns"]
        assert digest(root / (d + "-C.npz")) == p["thermal"]
        assert p["issue"] == meta["issue"] and p["water"] == meta["water"]
        assert p["relative_error"] < 1e-7
        with np.load(arr) as rows:
            n = len(x["times"])
            np.testing.assert_array_equal(rows["times"][:n], x["times"])
            cols = [list(LAYOUT).index(s) for s in TARGETS]
            predicted[k] = rows["temperatures"][:n, cols].astype(float)
        info[k] = p
        if k != "all":
            p["impulse"] = read(root / (d + "-pulse.json"))
            assert p["impulse"]["t"] == p["issue"] + 300
    np.testing.assert_array_equal(x["temperature"], predicted["all"])
    a = (predicted["hot"] - predicted["cold"]) / 2
    delta = np.abs((predicted["hot"] + predicted["cold"]) / 2 - predicted["all"])
    info["range"] = [float(np.min(a)), float(np.max(a))]
    info["limited"] = int(((a < 0) | (a > 1)).sum())
    info["size"] = int(a.size)
    info["asymmetry"] = float(delta.max())
    info["offsets"] = {
        s: [float(a[i, j]) for i in (0, 95, 671, -1)] for j, s in enumerate(TARGETS)
    }
    return np.clip(a, 0, 1), info


def formula(y, slow, anchor, career, harmonic, prior):
    """Replace total, long-term, or only borrowed departure retention."""
    base = centre(y)
    change = base - base[0]
    fast = y - base
    flux = harmonic - fast
    trend = slow - change
    offset = anchor - base[0]
    adjustment = flux + trend + offset
    np.testing.assert_allclose(
        adjustment, anchor + harmonic + slow - y, rtol=0, atol=1e-11
    )
    return {
        "pulse": y + career * adjustment,
        "swing": y + career * (offset + trend) + prior * flux,
        "change": y + prior * (offset + flux) + career * trend,
        "original": y + prior * adjustment,
    }


def compute(d):
    meta, x, data = setup(d)
    trace, meta["response"] = observed_response(d, x, meta)
    preds = {}
    for delay in (0, 4):
        donors, q = donor_inputs(x, data, delay)
        anchors = local_state(x, delay)
        meta["clocks" + str(delay)] = {"donors": sorted(donors), "fallback": []}
        for j, s in enumerate(TARGETS):
            if s not in anchors:
                continue
            v, fast, last = anchors[s]
            assert last <= meta["issue"] - 3600 * delay
            codes = sorted(set(q) - {LAYOUT[s]["channel"]})
            y = x["temperature"][:, j]
            f = x["remaining"][:, j]
            prediction = preds.setdefault(s, {"channel": y})
            local, damped = transferred(y, v, f, [donors[k] for k in codes])
            if not delay:
                prediction["damped"] = damped
            else:
                prediction["hold4"] = np.full_like(y, v)
                prediction["local4"] = local
            if len(codes) < 3 or fast is None:
                meta["clocks" + str(delay)]["fallback"].append(s)
                for k in ("original", *CASES):
                    prediction[k + str(delay)] = local
                continue
            a, _ = response(x["derivative"][:, j], x["depth"][:, j])
            inc = np.median([q[c]["tendency"] for c in codes], axis=0)
            slow = evolve(inc, a, np.ones_like(a))
            for k, v1 in formula(y, slow, v, trace[:, j], fast, f).items():
                prediction[k + str(delay)] = v1
    return (
        {
            s: {k: v[k] for k in METHODS}
            for s, v in preds.items()
            if set(v) == set(METHODS)
        },
        x["times"],
        meta,
    )


if __name__ == "__main__":
    report("advective", METHODS, compute)
