"""Retrieve only the fixed four-gauge public transfer. Never decode the responses."""
from pathlib import Path
import os

import collect

TESTS = {"spring": ("2021-04-01", "2021-04-17"), "autumn": ("2022-10-01", "2022-10-17")}


def main():
    assert Path.cwd().name == "bay_scheldt_20261229"
    assert collect.LAB == Path(os.environ["ST"]) / "lab"
    assert collect.LAB.parent.name == "scheldt"
    assert len(collect.SITES) == 4
    collect.WINDOWS = TESTS
    collect.stages()


if __name__ == "__main__":
    main()
