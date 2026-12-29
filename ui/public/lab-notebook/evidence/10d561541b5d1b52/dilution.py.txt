"""Compare additive and dilution hypotheses on identical supported reaches."""

import sys
from unittest.mock import patch
import numpy as np
import localization as loc
import instrument_stress as ins
import stress_check as score
from network_trial import issue_water
from breach import HERE, save

ARMS = (
    "fraction",
    "fracgain",
    "logwater",
    "loggain",
    "resolve",
    "fracpower",
    "tidalpower",
)
PROBES = (("omit", 434), ("low", 437), ("low", 434), ("low", 117), ("west", 434))
research_start = loc.research_start
proposal = loc.proposal


def mix(c, support, ratio, log):
    r = np.clip(ratio, -2.0 / 3.0, 2.0)
    if log:
        return c * np.expm1(support * np.log1p(r))
    return c * support * r


def state(*args, mode, **kw):
    saved = loc.decay
    g = args[1]
    tr = args[3]
    active = []

    def adjust(*params):
        _, t, h, data, obs, flow, v, inc, _ = params
        y, rows, noise, x = proposal(*params)
        for k in np.flatnonzero(y):
            power = y[k] * y[k]
            if mode in ("fracgain", "loggain"):
                y[k] *= power / (power + noise[k])
            if mode in ("resolve", "fracpower"):
                y[k] *= max(0.0, 1.0 - noise[k] / power)
            if mode == "tidalpower":
                y[k] *= power / (power + np.var(h[1:, k]))
            if not y[k] or v[k] <= 0 or g.channel_ids[k] == kw.get("skip"):
                continue
            if mode in ("resolve", "tidalpower"):
                active.append(None)
                continue
            mean = np.mean(h[1:, k]) + inc[k]
            j = tr.net.first[k]
            c = tr.c[j : j + tr.net.n[k]]
            maximum = 2.0 * c.max()
            if mean <= 0.0 or maximum <= 0.0:
                y[k] = 0.0
                continue
            active.append((c, y[k] / mean, maximum))
            # Factor the physical vector into one signed amplitude and
            # nonnegative weights, so the normal clipping and ledger apply.
            y[k] = np.sign(y[k]) * maximum
        return y, rows, noise, x

    def kernel(*params):
        support = saved(*params)
        spec = active.pop(0)
        if spec is None:
            return support
        c, ratio, maximum = spec
        return abs(mix(c, support, ratio, mode.startswith("log"))) / maximum

    with patch.object(loc, "proposal", adjust), patch.object(loc, "decay", kernel):
        r = loc.state(*args, mode="expectation", **kw)
    assert not active
    return r


def synthetic():
    c = np.array([0.0, 10.0, 10.0, 20.0])
    w = np.array([1.0, 0.0, 0.5, 1.0])
    for log in (True, False):
        for r in (-10.0, -0.35, 0.0, 0.35, 2.0, 5.0):
            z = mix(c, w, r, log)
            assert z[0] == z[1] == 0 and np.isclose(
                z[-1], 20.0 * np.clip(r, -2.0 / 3.0, 2.0)
            )
            assert min(c + z) >= 0.0 and max(abs(z)) <= 40.0 + 1.0e-10


def setup(name):
    assert name in ARMS
    ins.PREFIX = score.PREFIX = name + "-"
    ins.loc = sys.modules[__name__]
    ins.winner = lambda: name


if __name__ == "__main__":
    import json

    if sys.argv[1] == "check":
        synthetic()
    elif sys.argv[1] == "nominal":
        with patch.object(issue_water, "initialize", state):
            for a in ARMS:
                issue_water.replay(sys.argv[2], a)
    elif sys.argv[1] == "probe":
        ids = json.loads((HERE / "stress-scope.json").read_text())["channels"]
        for a in [x for x in sys.argv[3:] if not x.startswith("--")]:
            setup(a)
            for what, ch in (
                PROBES[:2]
                if "--first" in sys.argv
                else PROBES[2:]
                if "--rest" in sys.argv
                else PROBES
            ):
                k = ids.index(ch)
                ins.trial(sys.argv[2], [what], k, k + 1)
    elif sys.argv[1] == "screen":
        for a in [x for x in sys.argv[2:] if not x.startswith("--")]:
            setup(a)
            ins.plan()
            for what, ch in (
                PROBES[:2]
                if "--first" in sys.argv
                else PROBES[2:]
                if "--rest" in sys.argv
                else PROBES
            ):
                score.PREFIX = a + "-"
                # Each check reads its own channel from the normal case cache.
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
