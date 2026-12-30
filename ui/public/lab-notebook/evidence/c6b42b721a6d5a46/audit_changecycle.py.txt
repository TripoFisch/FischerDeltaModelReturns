"""Rebuild changecycle over the identical air measurements."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from air_stats import summarize
from point_stats import close


def inspect(folder):
    return summarize(folder, "changecycle", ["hourly", "middle", "scaled"])


if __name__ == "__main__":
    close("changecycle", inspect)
