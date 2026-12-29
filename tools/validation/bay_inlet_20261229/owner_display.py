"""Regenerate the registered survey map using shorter inset titles only."""

from contextlib import chdir
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import paths
from original import GRIDS, HERE, PERIODS, WORK, digest

original = paths.thumbnail


def thumbnail(ax, z, deep, labels, hot, job):
    label = {"B": "B   Ordinary tide, 100 m", "C": "C   Pia, 200 m"}[job[0]]
    return original(ax, z, deep, labels, hot, label)


if __name__ == "__main__":
    directory = WORK / "map"
    directory.mkdir(exist_ok=True)
    for dx in GRIDS:
        for period in PERIODS:
            key = f"ref-{period}-{dx}.json"
            copyfile(HERE / key, directory / key)
    with chdir(directory), patch.object(paths, "thumbnail", thumbnail):
        paths.inspect()
    assert digest(directory / "owners.json") == digest(HERE / "owners.json")
    new = Path("shore.png")
    assert not new.exists()
    copyfile(directory / "owners.png", new)
    print(digest(new))
