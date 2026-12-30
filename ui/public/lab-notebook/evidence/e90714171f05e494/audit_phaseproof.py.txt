"""Reproduce the phaseproof study on common clock support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delaycheck import assess
from records import finish, load


def inspect(folder):
    raw = load(folder / "phaseproof.json")
    checks = assess(raw, ["weighted", "best", "physical"])
    for h in ("0", "4"):
        used = []
        for q in raw["issues"].values():
            for item in q["sites"].values():
                details = item[h]["details"]
                if "weights" in details:
                    assert (
                        min(details["weights"]) >= 0
                        and abs(sum(details["weights"]) - 1) < 1e-8
                    )
                    assert details["prior"] >= 120 and details["validation"] >= 12
                    assert details["split"] == q["issue"] - (18 + int(h)) * 3600
                    used.append(details["choice"])
        checks[h]["fit"] = {
            "selected": [used.count(i) for i in range(3)],
            "used": len(used),
        }
    return checks


if __name__ == "__main__":
    finish("phaseproof", inspect)
