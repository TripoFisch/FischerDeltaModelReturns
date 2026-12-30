"""Paired forecast audit for the predeclared rolling exposure variant."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_cooldonors import compare, finish


def inspect(folder):
    return compare(folder, True)


if __name__ == "__main__":
    finish("coolwindow", inspect)
