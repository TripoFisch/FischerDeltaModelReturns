"""Preselect one time-domain model before opening two public windows."""

from pathlib import Path

import zeenetwork
from barrier import CASES

import accelerated
import branches
import flats
from effective import EFFECTIVE
from harness import save
from qualification import GRAPHS, candidates, order, read, refinement
from sections import variants
from trials import suite


def execute(choice):
    group = choice["group"]
    name, gate = choice["name"].rsplit("_", 1)
    assert group in (*GRAPHS, "axis", "effective", "coast")
    if group == "coast":
        return lambda p, series, step: accelerated.run(p, series, step, gate, (200, 3))
    if group in GRAPHS:
        spec = branches.tests(group.removesuffix("wet"), 1500)[name]
        method = flats.run if spec[1] else branches.run
        return lambda p, series, step: method(p, series, step, gate, spec)
    sections = variants()[0]
    if name == "original":
        change = None
    else:
        assert name in ("whole", "deepest", "mobile")
        change = sections[name]
    opening = EFFECTIVE if gate == "effective" else CASES[gate]
    return lambda p, series, step: zeenetwork.run(p, series, step, opening, change)


def pick():
    graph = read("refinement")
    valid = []
    rejected = []
    for trial in graph:
        rc = trial["coarse"]
        if trial["fine"]["full_series_pass"]:
            valid.append(rc)
        else:
            rejected.append(rc)
    # Only the first graph with a passing refinement is needed. Every graph
    # below it ranked worse under the exact same coarse tests.
    assert len(valid) <= 1
    fixed = candidates(("axis", "effective"))
    valid.extend(order(fixed))
    # A linear plane or the 4 m sensitivity cannot be selected. Operations
    # trials and diagnostic support reruns are outside the original contest.
    adaptive = candidates(("coast",))
    challenges = []
    for item in order(adaptive):
        label, gate = item["name"].rsplit("_", 1)
        key = "tight" + gate
        if not Path(key + "-ranking.json").is_file():
            suite(key, {label: (100, 3)}, runner=accelerated.run, gates=(gate,))
        fine = refinement(item, key, item["name"])
        challenges.append({"coarse": item, "fine": fine})
        save("surface-refinement", challenges)
        if fine["full_series_pass"]:
            valid.append(item)
            break
        rejected.append(item)
    values = order(valid)
    assert values
    record = {
        "ordered": values,
        "failed_refinements": rejected,
        "active_surface": adaptive,
        "choices_outside_selection": [
            "plane",
            "depth",
            "notice",
            "fixedmesh",
            "bisect",
            "halved",
        ],
        "choice": values[0],
    }
    assert not Path("selected.json").exists()
    save("selected", record)
    print("frozen", values[0])


if __name__ == "__main__":
    pick()
