"""Challenge the tidal trend and 25 h methods with identical gauge shifts."""

import sys
from unittest.mock import patch

import branch
from front_tide import trend


def run(case, name):
    factor = {"low3": 0.97, "high3": 1.03, "low10": 0.90, "high10": 1.10}[name]
    levels = trend(case, factor)
    correct = branch.correct

    def apply(st, info, arm):
        assert arm == "trend" + name
        result = correct(st, info, "corridor", levels, (factor, factor))
        result["levels"] = levels
        return result

    with patch.object(branch, "correct", apply):
        branch.run(case, "trend" + name)


if __name__ == "__main__":
    for name in ("low3", "high3", "low10", "high10"):
        run(sys.argv[1], name)
