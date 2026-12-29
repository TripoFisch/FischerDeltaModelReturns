"""Remove first-order timing and amplitude error before a starting salt increment."""

import sys
from unittest.mock import patch
import numpy as np
from scipy.optimize import lsq_linear
from network_memory import common, beyond
import localization as loc
import instrument_stress as ins
import stress_check as score
from network_trial import issue_water
from breach import HERE, save

ARMS = ("phased", "phasecommon", "phasegain", "swingfit", "swingcommon", "swingrepeat")
PROBES = (("low", 437), ("omit", 434), ("low", 434), ("low", 117), ("west", 434))
research_start = loc.research_start
proposal = loc.proposal


def fit(m, u, amplitude):
    # Both endpoints of each centered slope must predate or equal issue.
    ok = np.isfinite(u) & (u > 0)
    j = np.flatnonzero(ok[3:-3]) + 3
    assert len(j) and len(u) == len(m) == 301 and np.isfinite(m).all()
    hour = (j - 1) // 12
    w = 1.0 / np.bincount(hour)[hour]
    w /= w.sum()
    slope = 2.0 * (m[j + 3] - m[j - 3])
    a = np.column_stack([slope, m[j] - m[1:].mean()]) if amplitude else slope[:, None]
    diff = u[j] - m[j]
    scale = np.sqrt(w)
    x = scale[:, None] * (a - w @ a)
    z = scale * (diff - w @ diff)
    coeff = lsq_linear(x, z, bounds=(-1.0, 1.0)).x
    adjusted = diff - a @ coeff
    b = w @ adjusted
    signal = beyond(w @ u[j], b)
    halves = []
    for side in (j <= 150, j > 150):
        if not side.any():
            halves.append(0.0)
        else:
            halves.append(
                beyond(
                    np.average(u[j[side]], weights=w[side]),
                    np.average(adjusted[side], weights=w[side]),
                )
            )
    return dict(
        offset=b,
        signal=signal,
        halves=halves,
        lag=coeff[0],
        amplitude=coeff[-1] if amplitude else 0.0,
        noise=w @ ((adjusted - b) ** 2),
    )


def state(*args, mode, **kw):
    def adjust(*params):
        g, t, h, data, obs, flow, v, inc, _ = params
        y, r, noise, x = proposal(*params)
        value = {}
        for j, (_, k, _) in enumerate(obs):
            if "signal" not in r[j]:
                continue
            ans = fit(h[:, k] + inc[k], data[:, j], mode.startswith("swing"))
            s = ans["signal"]
            if mode not in ("phased", "swingfit"):
                s = common([s, r[j]["signal"]])
            if s and mode == "phasegain":
                s *= s * s / (s * s + ans["noise"])
            if mode == "swingrepeat" and not common([s, *ans["halves"]]):
                s = 0.0
            r[j].update(regression=ans, used=s)
            value.setdefault(k, []).append(s)
        for k, signals in value.items():
            y[k] = common(signals)
        return y, r, noise, x

    with patch.object(loc, "proposal", adjust):
        return loc.state(*args, mode="expectation", **kw)


def synthetic():
    j = np.arange(301) / 12.0
    m = 650.0 + 90.0 * np.sin(2 * np.pi * j / 12.42)
    for amp in (0.0, 0.3):
        u = m + 114.0 + amp * (m - m[1:].mean())
        u[3:-3] += 0.67 * 2.0 * (m[6:] - m[:-6])
        u[np.arange(301) % 3 != 0] = np.nan
        a = fit(m, u, amp != 0)
        assert np.allclose(
            [a["lag"], a["offset"], a["amplitude"]],
            [0.67, 114.0, amp],
            atol=1e-8,
            rtol=0,
        )
        print(a)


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
                PROBES[:1]
                if "--first" in sys.argv
                else PROBES[1:]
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
                PROBES[:1]
                if "--first" in sys.argv
                else PROBES[1:]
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
