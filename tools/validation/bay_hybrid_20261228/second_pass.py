"""Predeclared follow-up on existing nominal alternatives, no refitting."""

import json
import sys
from unittest.mock import patch
import sample_risk
import localization
import instrument_stress as ins
import stress_check as score
from breach import HERE, save

BACKUPS = ("meanreach", "medianreach", "expectation")
PROBE = (434, 133, 430)


def setup(name):
    assert name in BACKUPS
    ins.PREFIX = score.PREFIX = name + "-"
    ins.loc = localization if name == "expectation" else sample_risk
    ins.winner = lambda: name


def probe(c):
    full = json.loads((HERE / "stress-scope.json").read_text())["channels"]
    for name in BACKUPS:
        setup(name)
        for code in PROBE:
            k = full.index(code)
            ins.trial(c, ins.CONDITIONS, k, k + 1)


def initial():
    for name in BACKUPS:
        setup(name)
        save(
            name + "-stress-scope.json",
            dict(name=name, channels=PROBE, cases=ins.rt.CASES),
        )
        # Keep the diagnostic and the full evaluation in distinct files.
        with patch.object(score, "save", lambda f, x: save("probe-" + f, x)):
            score.assess(ins.CONDITIONS)
        ins.plan()


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "test":
        probe(args[1])
    elif args[0] == "screen":
        initial()
    else:
        setup(args[0])
        if args[1] == "score":
            score.assess(args[2:])
        else:
            ins.trial(args[1], args[2:], 0, 34)
