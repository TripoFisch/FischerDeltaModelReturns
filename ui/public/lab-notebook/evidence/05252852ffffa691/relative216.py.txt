"""Apply the registered station rules again using the prior momentum run as reference."""

import json
import sys
from pathlib import Path

from assess216 import score
from wet216 import ANGLES


def previous(results):
    for day in results.values():
        for v in day["sites"].values():
            scores = v["scores"]
            scores["original"] = scores["hydraulic"]
    grades = score(results)
    return {"reference": grades["original"], **{name: grades[name] for name in ANGLES}}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    values = previous(json.loads((folder / "results.json").read_bytes()))
    (folder / "previous.json").write_text(
        json.dumps(values, indent=2, allow_nan=False) + "\n"
    )
    for k in ANGLES:
        r = values[k]
        print(
            k,
            r["stations_better_both"],
            r["holland_all_three"],
            r["passes_errors"],
            r["all_errors_pass"],
            r["losses"],
        )
