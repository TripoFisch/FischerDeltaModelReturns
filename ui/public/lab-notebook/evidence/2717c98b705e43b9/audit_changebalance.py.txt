"""Verify existing controls plus variational predictions at the same support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess import summarize
from point_stats import close


def inspect(folder):
    return summarize(folder, "changebalance", ("daily", "continuous", "majority"))


if __name__ == "__main__":
    close("changebalance", inspect)
