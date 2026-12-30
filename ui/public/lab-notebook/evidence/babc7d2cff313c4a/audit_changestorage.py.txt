"""Recompute the earlier-year checks for changestorage."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annual_score import check
from point_stats import close


def inspect(folder):
    return check(folder, "changestorage")


if __name__ == "__main__":
    close("changestorage", inspect)
