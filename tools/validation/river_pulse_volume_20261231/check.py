"""Use the exact station-level gates of the earlier wave test."""
from pathlib import Path
import sys

from pulse import NAMES
from river_wave_consensus_20261231.evaluate import evaluation

if __name__ == "__main__":
    evaluation(*map(Path, sys.argv[1:]), names=NAMES)
