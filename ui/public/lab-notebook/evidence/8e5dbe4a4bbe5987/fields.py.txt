"""Build corrected fields from the existing public New Hope event receipts."""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
from address import HERE as OUTLET
from address import digest
from edge import Front
from frame import (
    CHECK,
    END,
    EVENT,
    IDS,
    MID,
    START,
    block,
    denominator,
    imagery,
    index,
    inside,
    pixel_area,
    prepare,
    representation,
    scale,
    z,
)

HERE = Path(__file__).resolve().parent
FIRST = "1986-03-14"
PAIRS = ((FIRST, START), (START, MID), (MID, END))
PRIMARY = {START: MID, MID: END}
PARTIAL = ("1986-03-30", "1986-05-17")
EAST = HERE.parent / "delta_flood_field_20261230/east.json"


def read(path):
    return json.loads(path.read_bytes())


def inputs():
    assert imagery.root.is_dir()
    info, data, times = prepare()
    receipts = read(OUTLET / "verified.json")
    for name, key in receipts["code"].items():
        assert digest(OUTLET / name) == key
    prior = read(CHECK / "recheck.json")["scenes"]
    rows = {}
    catalog = read(EVENT / "imagery.json")
    assert digest(imagery.root / "catalog.json") == catalog["catalog_sha256"]
    for previous in catalog["scenes"]:
        day = previous["acquisition"][:10]
        if day < FIRST:
            continue
        item = next(s for s in imagery.scenes if s["id"] == previous["item"])
        row, observed = imagery.labels(item)
        assert row["sha256"] == previous["sha256"]
        assert row["acquisition"] == previous["acquisition"]
        if day in prior:
            assert row == prior[day]["corrected"]
        rows[day] = row
        if day not in prior and day not in PARTIAL:
            assert row["usable"] == 0
            continue
        if day in data:
            np.testing.assert_array_equal(observed, data[day])
        data[day] = observed
        times[day] = datetime.fromisoformat(row["acquisition"])
    assert all(rows[d]["sufficient"] for pair in PAIRS for d in pair)
    assert all(0 < rows[t]["usable"] < 0.9 * len(IDS) for t in PARTIAL)
    info["photos"] = rows
    info["outlet_checks"] = digest(OUTLET / "verified.json")
    info["pond_summary"] = digest(EAST)
    return info, data, times


def geometry():
    fine = np.where(inside, z, np.inf)
    cell = np.full(len(block.bed), np.inf)
    np.minimum.at(cell, index[inside], z[inside])
    assert np.isfinite(cell).sum() == len(IDS)
    large = cell.reshape(block.ny, block.nx)
    dx = scale * 0.0001
    dy = imagery.KY * 0.0001
    assert abs(dx * dy - pixel_area) < 1e-6
    front = Front(fine, dx, dy, large, block.dx)
    threshold, curve = representation(True)
    # First wet height for a strict majority, and for an inclusive nine tenths.
    cells = index[inside]
    order = np.lexsort((z[inside], cells))
    starts = np.searchsorted(cells[order], IDS)
    ends = np.searchsorted(cells[order], IDS, side="right")
    sorted_z = z[inside][order]
    choices = []
    for target in (
        denominator.astype(int) // 2 + 1,
        (9 * denominator.astype(int) + 9) // 10,
    ):
        kth = starts + target - 1
        valid = kth < ends
        values = np.full(len(IDS), np.inf)
        values[valid] = sorted_z[kth[valid]]
        choices.append(values)
        for h in np.linspace(front.minimum, front.levels[-1], 9):
            count = np.bincount(
                cells, (z[inside] < h).astype(int), minlength=len(block.bed)
            )[IDS]
            np.testing.assert_array_equal(values < h, count >= target)
    np.testing.assert_array_equal(choices[0], threshold)
    assert np.all(choices[1] >= threshold)
    return front, choices, curve


def loss_rates():
    mm = read(EAST)["screened_means"]["residual_seepage"]["mm_day"]
    assert abs(mm - 0.26 * 0.3048 * 86400 * 1000 / 260487) < 1e-10
    return {"jones": ("volume", 300 * 0.3048**3), "pond": ("stage", mm * 0.001 / 86400)}


if __name__ == "__main__":
    receipt, obs, clock = inputs()
    model, thresholds, control = geometry()
    print("support", {k: int((v[0] >= 0).sum()) for k, v in obs.items()})
    print("terrain", model.levels.size, [int(sum(np.isfinite(b))) for b in thresholds])
    print(loss_rates())
