"""Score matched energy-limited lift with unchanged water and the old gauge rules."""

import sys
from pathlib import Path

from remix import MODES
from score_work import better, emit, evaluate


def grade(obs, folder):
    scores = evaluate(obs, folder, MODES)
    r = scores["all"]["all"]
    tests = {
        "primary": scores["guards"]["lift"]["passes"],
        "aligned": better(r, "lift", "aligned"),
        "slower": better(r, "lift", "steady"),
        "efficiencies": all(better(r, key) for key in ("weak", "strong")),
        "hard": better(r, "hard"),
        "footprint": better(r, "spread"),
    }
    scores["decision"] = {"tests": tests, "advance": all(tests.values())}
    return scores


if __name__ == "__main__":
    emit(grade(*map(Path, sys.argv[1:3])), Path(sys.argv[3]))
