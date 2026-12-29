"""Weight a full-tide signal without requiring separate half-tide agreement."""

import sys
from unittest.mock import patch
import numpy as np
import localization as loc
import instrument_stress as ins
import stress_check as score
from network_trial import issue_water
from breach import HERE, save

ARMS = ("fullgain", "fullmargin")
probe = (("low", 437), ("omit", 434), ("low", 434), ("low", 117))
research_start = loc.research_start
proposal = loc.proposal


def state(*args, mode, **kw):
    def change(*params):
        y, r, v, x = proposal(*params)
        if mode == "fullgain":
            z = y * y + v
            y *= np.divide(y * y, z, out=np.zeros_like(y), where=z > 0)
        else:
            assert mode == "fullmargin"
            y = np.sign(y) * np.maximum(0.0, abs(y) - np.sqrt(v))
        return y, r, v, x

    with patch.object(loc, "proposal", change):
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
        for a in sys.argv[3:]:
            setup(a)
            for what, ch in probe:
                k = ids.index(ch)
                ins.trial(sys.argv[2], [what], k, k + 1)
    elif sys.argv[1] == "screen":
        for a in sys.argv[2:]:
            setup(a)
            ins.plan()
            for what, ch in probe:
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
