"""Acquire eight public RWS water-level responses and leave them unopened."""

import os
from pathlib import Path

import collect

FRESH = {
    "may": ("2023-05-01", "2023-05-17"),
    "august": ("2024-08-01", "2024-08-17"),
}
REPEAT = {
    "winter": ("2022-02-01", "2022-02-17"),
    "summer": ("2021-09-01", "2021-09-17"),
    "spring": ("2021-04-01", "2021-04-17"),
}


if __name__ == "__main__":
    assert Path.cwd().name == "bay_heldout_20261229"
    assert collect.LAB == Path(os.environ["ST"]) / "lab"
    assert collect.LAB.parent.name == "heldout"
    assert len(collect.SITES) == 4
    collect.WINDOWS = FRESH
    collect.stages()
