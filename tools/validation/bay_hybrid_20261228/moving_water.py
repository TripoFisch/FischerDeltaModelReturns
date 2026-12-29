"""Research covariance for time, volume, renewal and dispersed parcel paths."""

import sys
from unittest.mock import patch
import numpy as np
import localization as loc
from network_trial import issue_water
import instrument_stress as ins
import stress_check as score
from breach import save, HERE

ARMS = (
    "carryflux",
    "carryturn",
    "carryboth",
    "carrycell",
    "packettime",
    "packetflux",
    "packetturn",
    "precision",
)
research_start = loc.research_start
proposal = loc.proposal
PROBES = (("low", 437), ("omit", 434), ("low", 434), ("low", 117), ("west", 434))


def response(x, q, v, n, length, lam, mode):
    dt = 300.0
    cumulative = np.r_[0.0, np.cumsum(dt * q[:, 0])]
    original = x * v[:-1] - cumulative[:-1]
    lower = np.minimum.accumulate(cumulative[:0:-1])[::-1]
    upper = np.minimum.accumulate((v - cumulative)[:0:-1])[::-1]
    valid = (original + lower >= 0.0) & (original <= upper)
    dest = (original[valid] + cumulative[-1]) / v[-1]
    weights = np.ones(len(dest))
    flux = abs(q[:, 0] * (1.0 - x) + q[:, 1] * x)
    if mode.endswith(("flux", "both")):
        weights *= flux[valid]
    if mode.endswith(("turn", "both")):
        outgoing = np.maximum(q[:, 1], 0.0) + np.maximum(-q[:, 0], 0.0)
        hazard = dt * outgoing / v[1:]
        weights *= np.exp(-np.cumsum(hazard[::-1])[::-1][valid])
    if mode.startswith("packet") or mode == "precision":
        # Integrate speed at each retained parcel, using the local flow
        # interpolated at the start of each step. Never cross a junction.
        begin = np.flatnonzero(valid)
        ids = np.arange(len(q))
        pos = (original[valid, None] + cumulative[None, :-1]) / v[:-1]
        speed = abs((1.0 - pos) * q[:, 0] + pos * q[:, 1]) / v[:-1]
        distance = (
            dt * length * np.sum(np.where(ids >= begin[:, None], speed, 0.0), axis=1)
        )
        var = 2.0 * lam * distance / length**2
        assert np.all(var >= 0)
        if mode == "precision":
            signal = (dest - x) ** 2
            weights *= np.divide(
                signal, signal + var, out=np.zeros_like(signal), where=signal + var > 0
            )
        else:
            nodes, w = np.polynomial.hermite_e.hermegauss(5)
            dest = (dest[:, None] + np.sqrt(var)[:, None] * nodes).ravel()
            weights = (weights[:, None] * w / w.sum()).ravel()
            weights[(dest < 0) | (dest > 1)] = 0.0
    cell = (np.arange(n) + 0.5) / n - x
    result = np.zeros_like(cell)
    for sign in (-1, 1):
        ok = ((dest - x) * sign > 0) & (weights > 0)
        spans = (dest[ok] - x) * sign
        if not spans.size:
            continue
        if mode == "carrycell":
            # Integrate the triangular function over the part of each
            # equal-volume cell that is on this side of the sensor.
            d = sign * cell[:, None]
            a = np.clip(d - 0.5 / n, 0.0, spans)
            b = np.clip(d + 0.5 / n, 0.0, spans)
            result += n * ((b - a) * (1.0 - (a + b) / (2.0 * spans))).mean(1)
        else:
            ix = cell * sign >= 0.0
            kernel = np.maximum(0.0, 1.0 - sign * cell[ix, None] / spans)
            result[ix] = kernel @ (weights[ok] / weights[ok].sum())
    return np.clip(result, 0.0, 1.0)


def state(*args, mode, **kw):
    _, g, water, tr, issue, *_ = args
    active = []

    def signal(*inputs):
        y, r, v, x = proposal(*inputs)
        active.extend(
            k
            for k in np.flatnonzero(y)
            if g.channel_ids[k] != kw.get("skip") and inputs[6][k] > 0
        )
        return y, r, v, x

    def kernel(x, q, v, n, _):
        k = active.pop(0)
        assert np.array_equal(q, water.flow[issue - 299 : issue + 1, k])
        return response(x, q, v, n, tr.net.length[k], tr.net.dispersion[k], mode)

    with patch.object(loc, "proposal", signal), patch.object(loc, "decay", kernel):
        info = loc.state(*args, mode="expectation", **kw)
    assert not active
    return info


def setup(name):
    assert name in ARMS
    ins.PREFIX = score.PREFIX = name + "-"
    ins.loc = sys.modules[__name__]
    ins.winner = lambda: name


if __name__ == "__main__":
    import json

    if sys.argv[1] == "nominal":
        with patch.object(issue_water, "initialize", state):
            for a in ARMS:
                issue_water.replay(sys.argv[2], a)
    elif sys.argv[1] == "probe":
        ids = json.loads((HERE / "stress-scope.json").read_text())["channels"]
        for a in sys.argv[3:]:
            setup(a)
            for what, ch in PROBES:
                k = ids.index(ch)
                ins.trial(sys.argv[2], [what], k, k + 1)
    elif sys.argv[1] == "screen":
        for a in sys.argv[2:]:
            setup(a)
            for what, ch in PROBES:
                save(
                    a + "-stress-scope.json",
                    dict(name=a, channels=[ch], cases=ins.rt.CASES),
                )
                score.assess([what], label="probe" + str(ch) + "-")
            ins.plan()
    else:
        setup(sys.argv[1])
        if sys.argv[2] == "score":
            score.assess(ins.CONDITIONS)
        else:
            ins.trial(sys.argv[2], ins.CONDITIONS, int(sys.argv[3]), int(sys.argv[4]))
