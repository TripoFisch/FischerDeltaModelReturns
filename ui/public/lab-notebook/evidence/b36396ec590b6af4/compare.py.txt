"""Check the extension against the frozen original and emit a compact inventory."""
from copy import deepcopy
import json
from pathlib import Path
import sys


def check(archive, revised):
    old = json.loads(archive.read_bytes())
    actual = deepcopy(revised)
    inventory = {}
    for name, region in actual["regions"].items():
        groups = inventory[name] = []
        for measure in region["measures"]:
            if not measure["complete"]:
                assert "lastMatch" not in measure
                continue
            info = measure.pop("lastMatch")
            n = measure["days"][-1]["pairs"]
            assert measure["total"]["stations"] <= info["count"] <= n
            assert 13*86400 < info["minSeconds"] <= info["medianSeconds"] <= info["maxSeconds"] <= 14*86400
            groups.append({"parameter": measure["parameter"], "role": measure["role"], **info})
    assert actual == old
    return inventory


if __name__ == "__main__":
    source = Path(__file__).resolve().parent
    original = source.parent / "forecast_evidence_20261231/sturgeon-observations.json"
    result = check(original, json.loads(Path(sys.argv[1]).read_bytes()))
    print("Exact match", len(result), sum(map(len, result.values())))
    (source / "inventory.json").write_text(json.dumps(result, indent=2) + "\n")
