"""Run the frozen inlet trials using the same input cases as the released branch trial."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

from inlet import boundary

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "twentyeighth"))

HOLD = {"20261202T0023Z": 1796169600, "20261220T0800Z-asof": 1797757200}
OTHER = {26: 1798262100, 27: 1798290900, 28: 1798301700, 29: 1798312500}


def run(region, case, ledger, work):
    # The water solver's runner requires Linux. Scoring and --help are portable.
    from run_trials import ISSUES, forecast, free, prepare, previous, settings

    tag = {"20261202T0023Z": "02", "20261220T0800Z-asof": "20"}[case.name]
    params, later = previous(ROOT.parent / "twentyfifth")
    stations = params["south"] + params["marsh"] + settings()["banks"]
    days = list(range(11, 15) if tag == "02" else range(20, 26))
    starts = {"first": {d: ISSUES[d] for d in days}, "late": {d: later[str(d)] for d in days}}
    if tag == "20":
        starts["later"] = OTHER
    work.mkdir(mode=0o700)
    case_data = prepare(region, case, work)
    free(work, case_data, days)
    with np.load(work / "base.npz") as data:
        base = dict(data)
    audit = json.loads((ROOT.parent / "twentyeighth/inventory.json").read_bytes())
    assert str(base["water_hash"]) == audit["first"+tag]["water_sha256"]
    g = case_data.grid
    hold = (HOLD[case.name]-g.t0)//g.dt
    assert g.t0 + hold*g.dt == HOLD[case.name]
    for group, times in starts.items():
        for arm in ("tide", "trend", "short"):
            arrays, budgets = {}, {}
            for key, issue in times.items():
                # The four subsequent starts use the last state checkpoint on Dec 25.
                day = key if group != "later" else 25
                first = (issue-g.t0)//g.dt
                source = boundary(case_data, first, hold, arm)
                grid, budgets[key] = forecast(work, case_data, base, day, issue, stations, "banks", ledger,
                                              forecast_sources=source, hours=24 if group == "later" else 120)
                arrays[str(key)] = grid
            np.savez(work / f"{group}-{arm}.npz", audit=json.dumps(budgets), **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "case", "ledger", "work"):
        parser.add_argument(name, type=Path)
    run(**vars(parser.parse_args()))
