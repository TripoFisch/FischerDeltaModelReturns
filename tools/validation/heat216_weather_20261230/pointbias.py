"""Keep measurement location and water temperature changes separate."""

import numpy as np
from campaign import LAYOUT, TARGETS, report
from clockgrid import donor_inputs, local_state
from heatimpulse import evolve, response
from networklag import setup, transferred
from thermfront import centre

CASES = ("persist", "offset", "shared", "steady")
METHODS = (
    "channel",
    "damped",
    "hold4",
    "local4",
    *[k + str(h) for h in (0, 4) for k in ("original", *CASES)],
)


def basis(y, v, periodic, shared, f):
    """Partition the forecast into channel change, measurement difference and cycle."""
    base = centre(y)
    delta = base - base[0]
    offset = v - base[0]
    fast = periodic - (y - base)
    change = shared - delta
    correction = offset + fast + change
    np.testing.assert_allclose(
        correction, v + periodic + shared - y, rtol=0, atol=1e-11
    )
    return {
        "original": y + f * correction,
        "persist": v + periodic + delta + f * change,
        "offset": y + offset + f * (fast + change),
        "shared": v + periodic + shared,
        "steady": v + periodic,
    }


def target_series(x, data, delay):
    donors, q = donor_inputs(x, data, delay)
    anchors = local_state(x, delay)
    for j, s in enumerate(TARGETS):
        if s not in anchors:
            continue
        codes = sorted(set(q) - {LAYOUT[s]["channel"]})
        y = x["temperature"][:, j]
        f = x["remaining"][:, j]
        v, fast, t = anchors[s]
        assert t <= x["history"][-1] - 3600 * delay
        local, damped = transferred(y, v, f, [donors[k] for k in codes])
        controls = (
            {"damped": damped, "channel": y}
            if delay == 0
            else {"hold4": np.full_like(y, v), "local4": local}
        )
        slow = None
        if len(codes) >= 3 and fast is not None:
            a, _ = response(x["derivative"][:, j], x["depth"][:, j])
            inc = np.median([q[c]["tendency"] for c in codes], axis=0)
            slow = evolve(inc, a, np.ones_like(a))
        proof = {"t": t, "peers": len(codes), "qualified": slow is not None}
        yield s, j, controls, proof, (y, v, fast, slow, f)


def compute(d):
    meta, x, data = setup(d)
    forecasts = {}
    for delay in (0, 4):
        log = meta[str(delay)] = {}
        for s, j, controls, proof, parts in target_series(x, data, delay):
            log[s] = proof
            if not proof["qualified"]:
                continue
            out = forecasts.setdefault(s, {})
            out.update(controls)
            for k, p in basis(*parts).items():
                out[k + str(delay)] = p
    return (
        {
            s: {k: v[k] for k in METHODS}
            for s, v in forecasts.items()
            if set(v) == set(METHODS)
        },
        x["times"],
        meta,
    )


if __name__ == "__main__":
    report("pointbias", METHODS, compute)
