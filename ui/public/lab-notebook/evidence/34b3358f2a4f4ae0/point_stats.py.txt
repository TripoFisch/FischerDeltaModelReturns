"""Public numerical checks from the fixed sensor and issue set. Standard library only."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "heat216_tidal_20261230"
sys.path.insert(0, str(OLD))
from compare import GROUPS, REACH, group_stats, load, sample
from compare import contrast as compare_to

PRIOR = load(OLD / "pairshadow.json")
CLUSTERS = ("earlier", "additional", "fixed")
ADDED = {s for r in REACH["issues"].values() for s in r["new"]}


def read(folder, name):
    raw = load(folder / (name + ".json"))
    assert (
        raw["archive"] == PRIOR["archive"]
        and raw["issues"].keys() == PRIOR["issues"].keys()
    )
    for day, row in raw["issues"].items():
        old = PRIOR["issues"][day]
        assert old["issue"] == row["issue"] and old["receipt"] == row["receipt"]
        assert old["sites"].keys() == row["sites"].keys()
        for site, rec in row["sites"].items():
            assert set(rec) == set(old["sites"][site]) == {"0", "4"}
    return raw


def samples(data, group, band, *, support=None):
    view = group_stats(data, group, band)
    if band in ("all", "changes"):
        n = GROUPS[group]["comparisons"][support or band]["n"]
        assert view["n"] == n
    return view


def difference(view, key, ref):
    return sample([r[key] - r[ref] for r in view["launch"].values()])


def close(name, inspect):
    if not __debug__:
        raise RuntimeError("Assertions are required")
    assert inspect(ROOT) == load(ROOT / (name + "-checks.json")), name
    print(name, "verified")


def contrast(view, key, *controls):
    return compare_to(view, key, *controls)
