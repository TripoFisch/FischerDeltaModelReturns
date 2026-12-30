"""Recompute the real delayed measurements available before any gap estimates."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_networklag import validate_inputs
from weather_review import campaign, finish, load


def inspect(folder):
    controls = {
        k + str(h): ("hold" + str(h), "local" + str(h))
        for h in (2, 4)
        for k in ("admit", "model", "impulse", "repeat")
    }
    raw, out = campaign(folder, "gapbridge", tuple(controls), controls)
    ref = load(ROOT / "networklag.json")
    counts = {}
    for d, z in raw["issues"].items():
        m = z["meta"]
        validate_inputs(m, d)
        counts[d] = {}
        for h, r in m["lag"].items():
            assert int(h) in (2, 4) and r["cutoff"] == m["issue"] - 3600 * int(h)
            n = 4 * int(h)
            admitted = r["donors"]
            for s, v in admitted.items():
                assert 80 <= v["n"] <= 100 - n
                assert n <= v["latest"] <= n + 4
                assert 0 <= v["repeat_fallback"] <= n and v["model_fallback"] == 0
            falls = 0
            for s, row in z["scores"].items():
                t = r["targets"][s]
                assert r["cutoff"] - 14400 <= t["last"] <= r["cutoff"]
                assert len(admitted) - 1 <= t["peers"] <= len(admitted)
                falls += int(t["peers"] < 3)
                for b, a in row.items():
                    if not a:
                        continue
                    current = dict(zip(raw["methods"], a[1:], strict=True))
                    original = ref["issues"][d]["scores"][s][b]
                    other = dict(zip(ref["methods"], original[1:], strict=True))
                    for code in ("local", "hold"):
                        assert current[code + h] == other[code + h]
            counts[d][h] = [len(admitted), falls]
    out["donors_and_fallbacks"] = counts
    return out


if __name__ == "__main__":
    finish("gapbridge", inspect)
