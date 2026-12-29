"""Estimate tide-wide evidence and preserve the guarded physical restart."""

import sys
from unittest.mock import patch
import numpy as np

from network_memory import common, beyond
import localization as loc
import instrument_stress as ins
import stress_check as score
from network_trial import issue_water
from breach import HERE, save

ARMS = ("central50", "central68", "central80", "powermax", "powerpair")
PROBES = (("omit", 434), ("low", 437), ("low", 434), ("low", 117), ("west", 434))
research_start = loc.research_start
proposal = loc.proposal


def state(*args, mode, **kw):
    def adjust(*params):
        g, t, h, data, obs, flow, v, inc, _ = params
        y, rows, noise, x = proposal(*params)
        signals = {}
        for j, (_, k, _) in enumerate(obs):
            row = rows[j]
            if "signal" not in row:
                continue
            s = row["signal"]
            observed = data[:, j]
            mean = h[:, k] + inc[k]
            valid = np.flatnonzero(
                np.isfinite(observed) & (observed > 0) & (np.arange(301) > 0)
            )
            if mode.startswith("central"):
                hours = (valid - 1) // 12
                values = []
                for slot in np.unique(hours):
                    q = valid[hours == slot]
                    m = observed[q].mean()
                    values.append(beyond(m, m - mean[q].mean()))
                alpha = 0.5 * (1.0 - int(mode[-2:]) / 100.0)
                lo, hi = np.quantile(values, [alpha, 1.0 - alpha])
                s = common([s, lo, hi])
            elif s:
                a = observed[valid]
                b = mean[valid]
                va, vb = np.var(a), np.var(b)
                scatter = max(va, vb, np.var(a - b)) if mode == "powermax" else va + vb
                s *= max(0.0, 1.0 - scatter / s**2)
            row["used"] = s
            signals.setdefault(k, []).append(s)
        for k, u in signals.items():
            y[k] = common(u)
        return y, rows, noise, x

    with patch.object(loc, "proposal", adjust):
        return loc.state(*args, mode="expectation", **kw)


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
