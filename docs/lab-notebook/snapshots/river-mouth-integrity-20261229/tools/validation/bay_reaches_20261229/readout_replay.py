"""Validate a clean rerun, retaining the original study receipts and inputs."""

import sys, hashlib, json
from pathlib import Path
from sherman import HERE, SCR, save

records = [f.name for f in HERE.glob("*-restart*-trial.json")]
assert len(records) == 54
controls = ["oscillator.py"] + [p.name for p in HERE.glob("*-meter-innovation.csv")]
summary = [
    "consistent-september.json",
    "osc-pairs.csv",
    "osc-scores.csv",
    "staged-pairs.csv",
    "staged-scores.csv",
]


def check():
    state = {}
    for name in sorted(records + controls + summary):
        raw = (HERE / name).read_bytes()
        if name in controls:
            assert (
                raw
                == (
                    SCR / "inputs-copy" / "tools" / "validation" / HERE.name / name
                ).read_bytes()
            )
        state[name] = hashlib.sha256(raw).hexdigest()
    return state


if __name__ == "__main__":
    if sys.argv[1] == "before":
        save("readout-before.json", check())
    else:
        v = check()
        expected = json.loads((HERE / "readout-before.json").read_bytes())
        different = {
            k: (expected.get(k), x) for k, x in v.items() if expected.get(k) != x
        }
        print(len(v), list(different))
        save("readout-repeated.json", dict(items=v, differences=different))
        assert v == expected
