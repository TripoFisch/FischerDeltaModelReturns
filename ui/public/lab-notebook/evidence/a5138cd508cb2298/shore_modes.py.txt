"""Hold the prior astronomical tide and resistance fixed while varying storage."""

import sys
from copy import copy
from pathlib import Path
from time import monotonic
from unittest.mock import patch

import numpy as np

from route import BANK, PAIR, PREVIOUS, WORK, YEAR, frozen, old, read, save, sha
from wetland_wave import Wetland, exact

OPTIONS = ("standard", "drain", "wet", "delay", "joint", "direct")
CONFIG = {
    key + ("" if grid == "parts" else "300"): (grid, key)
    for grid in PAIR
    for key in OPTIONS
}


def potential(epoch, tag, choice):
    assert tag in PAIR and epoch in YEAR and choice in OPTIONS
    grid, sites, _ref = old.survey(tag)
    record = read(f"area-{epoch}-{tag}.json")
    assert record["lock"] == frozen("capacity") and record["passing"]
    cold = record["source"]
    rates = BANK / cold["rate"]
    assert sha(rates) == cold["rate_sha256"]
    path = WORK / record["file"]
    assert sha(path) == record["sha256"]
    field = dict(np.load(path, allow_pickle=False))
    if choice == "standard":
        field["active"] = grid["cells"].copy()
    if choice in ("standard", "drain"):
        field["extra"].fill(0.0)
    if choice not in ("delay", "joint"):
        field["tau"].fill(0.0)
    else:
        assert record["allow_delay"]
    if choice not in ("joint", "direct"):
        for key in ("a", "b", "width"):
            field[key] = field[key][:0]
    field.pop("opening")
    model = Wetland(grid, **field)
    model.rate = np.load(rates, allow_pickle=False)["rate"]
    return model, grid, sites, cold


def check():
    assert not Path("tanks.json").exists()
    save("tanks", {"lock": frozen("waves"), "tests": exact()})


def reference(item, previous):
    prior = PREVIOUS / previous["reference"]
    assert sha(prior) == previous["sha256"]
    match = np.load(prior, allow_pickle=False)
    trial = np.load(item["file"], allow_pickle=False)
    error = {}
    for k in ("level", "velocity", "unit_boundary_at_sf"):
        error[k] = float(np.max(abs(match[k] - trial[k])))
    for k in ("stations", "nodes", "supported", "close", "frequency_cph", "names"):
        np.testing.assert_array_equal(match[k], trial[k])
    assert max(error.values()) < 1.0e-9
    return error


def task(epoch, key):
    assert epoch in YEAR and key in CONFIG
    lock = frozen("waves")
    tag, choice = CONFIG[key]
    file = f"trial-{epoch}-{key}"
    assert not Path(file + ".json").exists()
    assert not Path(epoch + "-" + key + ".npz").exists()
    if choice != "standard":
        label = "standard" if tag == "parts" else "standard300"
        record = read(f"trial-{epoch}-{label}.json")
        assert record["lock"] == lock and record["admissible"] and record["control"]
    start = monotonic()
    model, grid, sites, cold = potential(epoch, tag, choice)
    _, law, coef, _ = old.fit(epoch)
    budget = old.pm.tidal_budget

    def storage(basin, sol, w, scale):
        # The previous check uses c @ level. Dynamic flat storage adds
        # a quadrature term to the in-phase surface displacement.
        assert basin is model
        wrapper = copy(basin)
        wrapper.c = model.capacity(w)
        return budget(wrapper, sol, w, scale)

    assert old.pm.STORE == WORK
    with (
        patch.object(old.pm, "Basin", return_value=model),
        patch.object(old.pm, "tidal_budget", storage),
    ):
        report, rows = old.pm.run_mode(
            epoch, key, tag, {"storage": choice}, grid, sites, coef, law
        )
    assert len(rows) == 56 and max(report["residuals"].values()) < 1.0e-7
    if choice == "standard":
        report["control"] = reference(report, cold)
    save(f"balance-{epoch}-{key}", rows)
    report.update(admissible=True, lock=lock, elapsed_s=monotonic() - start)
    save(file, report)
    print(
        epoch,
        key,
        round(report["elapsed_s"], 2),
        round(report["m2"]["prism_m3"] / 1.0e6, 3),
        flush=True,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    else:
        assert read("tanks.json")["lock"] == frozen("waves")
        for name in sys.argv[2:]:
            task(sys.argv[1], name)
