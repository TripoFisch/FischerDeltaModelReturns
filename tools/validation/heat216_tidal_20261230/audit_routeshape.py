"""Rebuild the split forecasting comparison from paired records."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_pairshadow import assess
from records import finish


def inspect(folder):
    return assess(
        folder, "routeshape", ("regional_fast", "difference_fast", "two_days")
    )


if __name__ == "__main__":
    finish("routeshape", inspect)
