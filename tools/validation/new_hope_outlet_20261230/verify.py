"""Rebuild source receipts, outlet traces and all imagery comparisons offline."""

from pathlib import Path
from tempfile import TemporaryDirectory
from importlib.metadata import version
import json
import platform
import shutil
import subprocess
import sys

import numpy as np
from scipy import ndimage

from address import digest, HERE, save
from budget import (
    START,
    MID,
    END,
    DATES,
    RATES,
    trial,
    prepare,
    representation,
    tile,
    z,
    inside,
    controls,
)
from route import spread, levels


def graph_tests():
    # Exhaustive threshold reachability on small random networks is
    # independent of the production study's priority-queue pass algorithm.
    rng = np.random.default_rng(348)
    graphs = terrain = 0
    for _ in range(20):
        b = rng.integers(-2, 6, 16).astype(float)
        arcs = rng.integers(0, [16, 16, 2], size=(37, 3)).tolist()
        outlets = [1, 8]
        for reverse in (False, True):
            profile = levels(b, arcs, outlets, reverse)
            for h in np.unique(b):
                wet = b <= h
                connected = np.zeros(b.shape, bool)
                connected[outlets] = wet[outlets]
                for _ in range(len(b)):
                    for a, v, known in arcs:
                        if not (wet[a] and wet[v]):
                            continue
                        if known:
                            connected[a] |= connected[v]
                        elif reverse:
                            connected[a] = connected[v] = connected[a] or connected[v]
                np.testing.assert_array_equal(profile <= h, connected)
                graphs += 1
        grid = rng.integers(-2, 6, size=(10, 13))
        supported = rng.random(size=grid.shape) > 0.2
        limit = np.where(
            rng.random(size=grid.shape) > 0.86,
            grid + rng.integers(0, 5, size=grid.shape),
            np.inf,
        )
        surface = spread(grid, supported, limit)
        for h in range(-2, 10):
            target = supported & (grid <= h)
            reach = ndimage.binary_propagation((limit <= h) & target, mask=target)
            np.testing.assert_array_equal(surface <= h, reach)
            terrain += 1
    return graphs, terrain


def isolated_rate_checks(record):
    # The contact-only controls using the largest *terminal* lowland do use
    # the end date. Only the common-surface constant-rate trial here is
    # claimed to be computable from the March label set and an external rate.
    _, labels, times = prepare()
    bed, curve = representation(True)
    independent = 0
    cache = {}
    for phase in [0, 1]:
        # Deliberately perturb training observations only. No cache edits.
        altered = {k: v.copy() for k, v in labels.items()}
        mask = np.flatnonzero((tile == phase) & (altered[END][0] == 1))
        altered[END][0, mask[:40]] = 0
        original = record["runs"]["majority"]["folds"][phase]
        updated = trial(
            0,
            phase,
            altered,
            times,
            dict(uniform=z[inside], all_ditches=z[inside]),
            bed,
            curve,
            cache,
        )
        assert updated["finish_m3"] != original["finish_m3"]
        for name in ["run_300", "run_780"]:
            previous = original["paths"]["uniform"]["scenarios"][name]
            response = updated["paths"]["uniform"]["scenarios"][name]
            for date in DATES[1:]:
                for field in ("actual_m3", "removed_m3"):
                    assert previous[date][field] == response[date][field]
                for field in ("cells", "water", "model", "excess", "missed", "errors"):
                    assert (
                        previous[date]["scores"][field]
                        == response[date]["scores"][field]
                    )
                independent += 1
        expected = (
            original["start_m3"]
            - RATES[300] * (times[MID] - times[START]).total_seconds()
        )
        actual = original["paths"]["uniform"]["scenarios"]["run_300"][MID]["actual_m3"]
        assert abs(expected - actual) < 1e-6
    return independent


def balances(record):
    pairs = 0
    count = 0
    for study in record["runs"].values():
        for fold in study["folds"]:
            va = fold["start_m3"]
            for channel in fold["paths"].values():
                for scenario, values in channel["scenarios"].items():
                    for d in DATES[1:]:
                        row = values[d]
                        assert 0 <= row["removed_m3"] <= va + 1e-5
                        assert channel["minimum_m3"] <= row["actual_m3"] <= va + 1e-5
                        assert abs(row["removed_m3"] + row["actual_m3"] - va) < 1e-5
                        assert row["balance_error_m3"] < 1e-5
                        count += 1
                for d in DATES[1:]:
                    values = channel["scenarios"]
                    for rate in RATES:
                        capped = values[f"cap_{rate}"][d]["actual_m3"]
                        independent = values[f"run_{rate}"][d]["actual_m3"]
                        linear = values["linear"][d]["actual_m3"]
                        assert abs(capped - max(linear, independent)) < 1e-5
                        pairs += 1
    return count, pairs


def replay(event, prior, folder):
    controls()
    source = json.loads((HERE / "results.json").read_bytes())
    topology, heights = graph_tests()
    independent = isolated_rate_checks(source)
    count, pairs = balances(source)
    summary = dict(
        python=platform.python_version(),
        dependencies={
            module: version(module)
            for module in ("numpy", "scipy", "rasterio", "shapely", "pyproj")
        },
        code={p.name: digest(p) for p in HERE.glob("*.py")},
        reproduced={},
        directed_thresholds=topology,
        terrain_thresholds=heights,
        march_only_controls=independent,
        water_budget_checks=count,
        capacity_checks=pairs,
    )
    with TemporaryDirectory(dir=folder) as scratch:
        work = Path(scratch) / "repo/tools/validation" / HERE.name
        work.mkdir(parents=True)
        for directory in (
            "new_hope_partition_20261230",
            "new_hope_events_20261230",
            "ground_projection_20261230",
        ):
            (work.parent / directory).symlink_to(
                HERE.parent / directory, target_is_directory=True
            )
        for path in HERE.glob("*.py"):
            shutil.copyfile(path, work / path.name)
        for filename, arguments in [
            ("address.py", [prior, folder]),
            ("receivers.py", [folder]),
            ("budget.py", [event, prior, folder]),
            ("contacts.py", [event, prior, folder]),
        ]:
            subprocess.run(
                [sys.executable, str(work / filename)] + list(map(str, arguments)),
                timeout=110,
                check=True,
                stdout=subprocess.DEVNULL,
            )
        for filename in ["source.json", "water.json", "results.json", "contacts.json"]:
            expected = digest(HERE / filename)
            assert expected == digest(work / filename)
            summary["reproduced"][filename] = expected
    save(HERE / "verified.json", summary)
    print(summary)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("Supply private event, line and outlet caches")
    replay(*(Path(p).resolve() for p in sys.argv[1:]))
