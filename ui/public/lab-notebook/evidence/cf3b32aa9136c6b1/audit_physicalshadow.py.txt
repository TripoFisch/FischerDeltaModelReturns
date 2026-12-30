"""Verify every portable trajectory summary against the earlier research arrays."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import ROOT, finish, load

PREVIOUS = load(ROOT / "physicalclock.json")
ORDER = load(ROOT / "jointclock.json")["omit"]


def inspect(folder):
    raw = load(folder / "physicalshadow.json")
    assert (
        raw["archive"] == PREVIOUS["archive"]
        and raw["issues"].keys() == PREVIOUS["issues"].keys()
    )
    counts = {
        h: {"trajectories": 0, "fallback": 0, "blocked": 0, "maximum": 0.0}
        for h in ("0", "4")
    }
    for d, q in raw["issues"].items():
        ref = PREVIOUS["issues"][d]
        assert (
            q["receipt"] == ref["receipt"] and q["sites"].keys() == ref["sites"].keys()
        )
        for s, v in q["sites"].items():
            for h, r in v.items():
                old = ref["sites"][s][h]
                expected = [old["all"]["all"][-1], *(old[o] for o in ORDER[1:])]
                assert (
                    max(abs(x - y) for x, y in zip(expected, r["rmse"], strict=True))
                    < 1e-6
                )
                assert r["max"] < 1e-6 and r["refused"] == (15 if h == "0" else 16)
                count = counts[h]
                count["trajectories"] += len(expected)
                count["blocked"] += r["refused"]
                count["fallback"] += r["fallback"]
                count["maximum"] = max(count["maximum"], r["max"])
    for h, r in counts.items():
        assert r["trajectories"] == 94 * 7 and r["fallback"] == (0 if h == "0" else 12)
    return counts


if __name__ == "__main__":
    finish("physicalshadow", inspect)
