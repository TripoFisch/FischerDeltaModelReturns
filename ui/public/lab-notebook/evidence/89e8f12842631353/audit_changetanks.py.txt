"""Recompute changetanks on each reporting clock and original support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess import summarize
from point_stats import close


def inspect(folder):
    return summarize(folder, "changetanks", ["dual", "delayed", "local_rate"])


if __name__ == "__main__":
    close("changetanks", inspect)
