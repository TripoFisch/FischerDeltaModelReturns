"""Check the three blended forecast hypotheses under matched weather."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_pairedair import analyze
from records import finish


def inspect(folder):
    return analyze(folder, "airsplit", ("equal", "third", "marine"))


if __name__ == "__main__":
    finish("airsplit", inspect)
