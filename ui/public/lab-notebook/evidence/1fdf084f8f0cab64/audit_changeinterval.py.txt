"""Compare the paired and serial air estimates on the exact prior observed mask."""

import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_changebound as old
from point_stats import ROOT, close, load, read


def inspect(folder):
    raw = read(folder, "changeinterval")
    solved = load(ROOT / "changeforcing.json")
    # The original interval checker takes columns four and six as comparators.
    # Project the paired and new air estimates into those columns in memory.
    for row in solved["issues"].values():
        for site in row["sites"].values():
            for h, trial in site.items():
                for b in ("all", "changes"):
                    item = trial[b]
                    item[4], item[6] = item[6], item[7]
                site[h] = {"band": trial}
    with (
        patch.object(old, "PRIOR", solved),
        patch.object(old, "read", return_value=raw),
    ):
        return old.inspect(folder)


if __name__ == "__main__":
    close("changeinterval", inspect)
