"""Use the identical station and QUAL records for the prelaunch tests."""

from pathlib import Path
import sys

from compare_station import compare
from pretest import METHODS


if __name__ == "__main__":
    compare(Path(sys.argv[1]), METHODS)
