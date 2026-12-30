"""Check paired moistpoint evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import ROOT, compare, sample
from phase_check import phases
from records import finish, load


def inspect(folder):
    raw = load(folder / "moistpoint.json")
    checks = compare(
        raw,
        [
            "relative_rolling",
            "relative_joint",
            "relative_volume",
            "depression_rolling",
            "depression_joint",
            "depression_volume",
            "issued_rolling",
            "issued_joint",
            "issued_volume",
        ],
    )
    checks["phases"] = phases(raw)
    for record in raw["issues"].values():
        for key in ("relative", "depression", "issued"):
            receipts = {v["details"][key] for v in record["sites"].values()}
            assert len(receipts) == 1 and len(next(iter(receipts))) == 64
    old = load(ROOT / "jointlag-checks.json")
    for g in ("earlier", "additional", "fixed"):
        changes = {}
        for k in raw["methods"][5:]:
            base = k.split("_")[1]
            deltas = {
                d: v[k] - old[g]["launch"][d][base]
                for d, v in checks[g]["launch"].items()
            }
            paired = sample(list(deltas.values()))
            changes[k] = {
                "paired": paired,
                "old_worst": max(deltas[d] for d in ("09-03", "09-18", "10-03")),
                "daily": checks[g]["changes"]["mean"][k]
                - old[g]["changes"]["mean"][base],
            }
        checks[g]["paired"] = changes
    return checks


if __name__ == "__main__":
    finish("moistpoint", inspect)
