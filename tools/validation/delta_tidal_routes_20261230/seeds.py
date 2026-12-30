"""Repeat just the prospective arms with new random draws."""

import sys
from pathlib import Path

import long

long.SEEDS = tuple(range(401, 413))
long.ROLLOVER = ()
if __name__ == "__main__":
    long.run(*map(Path, sys.argv[1:4]), *sys.argv[4:])
