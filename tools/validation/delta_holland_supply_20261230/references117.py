"""Use unchanged station eligibility and gate against two earlier physical references."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
from sources117 import PRIOR


def compare(folder):
    earlier = json.loads(PRIOR.read_bytes())["cases"]
    data = json.loads((folder / "results.json").read_bytes())
    summary = json.loads((folder / "summary.json").read_bytes())
    out = {}
    for ref in ("original", "deep_end_100"):
        rows = {}
        for d, row in data.items():
            sites = {}
            for s, v in row["sites"].items():
                prior = earlier[d]["sites"][s]
                assert v["observations"] == prior["observations"]
                sites[s] = {"scores": {"original": prior["scores"][ref], **v["scores"]}}
            rows[d] = {"sites": sites}
        with patch.object(compare216, "CASES", tuple(summary)):
            out[ref] = compare216.grade(rows)
        print(ref, [k for k, item in out[ref].items() if item.get("all_errors_pass")])
    for k in ("old_arms", "cycle", "suspension"):
        print(
            k,
            max(
                (v, s, m)
                for s, r in summary[k]["changes_percent"].items()
                for m, v in r.items()
            ),
        )
    (folder / "references.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
