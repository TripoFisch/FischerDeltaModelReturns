"""Independent land/water checks on alternating kilometre-scale tiles.

This inverts an observed footprint to an equivalent level. It cannot determine
individual pump, rainfall, evaporation, infiltration, return or breach flows.
"""

from datetime import datetime
import json
import numpy as np
from imagery import BLOCK, IDS, HERE, root

metadata = json.loads((HERE / "imagery.json").read_bytes())
times = {
    x["acquisition"][:10]: datetime.fromisoformat(x["acquisition"])
    for x in metadata["scenes"]
    if x["sufficient"] and x["acquisition"][:10] >= "1986-02-21"
}
states = np.load(root / "states.npz", allow_pickle=False)
bed = np.asarray(BLOCK.bed)[IDS]
area = BLOCK.dx**2
sill = min(min(z) for _, _, z in BLOCK.breaches)
tile = (IDS % BLOCK.nx // 10 + IDS // BLOCK.nx // 10) % 2
choices = ["majority", "core"]


def level(z, y):
    """Occupancy quantile with midpoint convention. Preserve equal-height ties."""
    valid = y >= 0
    zz = np.sort(z[valid])
    n = int((y == 1).sum())
    assert len(zz)
    if n == 0:
        return float(zz[0])  # upper bound under zero wet observations
    if n == len(zz):
        return float(zz[-1])  # lower bound under complete inundation
    return float((zz[n - 1] + zz[n]) / 2)


def storage(z, h):
    return float(np.maximum(h - z, 0.0).sum() * area)


def check(z, y, train):
    take = tile == train
    valid = (~take) & (y >= 0)
    reference = y[valid] == 1
    h = level(z[take], y[take])
    wet = z[valid] < h
    majority = (y[take] == 1).sum() * 2 > (y[take] >= 0).sum()
    error = int((wet != reference).sum())
    uniform = int((reference != majority).sum())
    union = int((wet | reference).sum())
    return dict(
        train=int(train),
        test_cells=int(valid.sum()),
        observed_wet=int(reference.sum()),
        predicted_wet=int(wet.sum()),
        inferred_m=h,
        inferred_m3=storage(z, h),
        error=error,
        uniform=uniform,
        all_dry=int(reference.sum()),
        all_wet=int((~reference).sum()),
        false_wet=int((wet & ~reference).sum()),
        missed=int((~wet & reference).sum()),
        intersection_over_union=float((wet & reference).sum() / union)
        if union
        else None,
        better=error < uniform,
    )


def inventory(z, dates, code):
    series = []
    prev = None
    for day in dates:
        y = states[day][code]
        h = level(z, y)
        m = storage(z, h)
        row = dict(
            day=day,
            eligible=int((y >= 0).sum()),
            water=int((y == 1).sum()),
            h_m=h,
            volume_m3=m,
            below_modern_sill_m=sill - h,
        )
        if prev:
            sec = (times[day] - times[prev]).total_seconds()
            row["seconds"] = sec
            row["net_loss_m3_s"] = (series[-1]["volume_m3"] - m) / sec
        series.append(row)
        prev = day
    return series


if __name__ == "__main__":
    report = dict(
        terrain_sha256=metadata["terrain_sha256"],
        grid_size=len(IDS),
        tile_counts=np.bincount(tile).tolist(),
        cell_m2=area,
        minimum_sill_m=sill,
        scores={},
        full_fit={},
    )
    for j, name in enumerate(choices):
        report["full_fit"][name] = inventory(bed, times, j)
        rows = {}
        for day in times:
            pair = [check(bed, states[day][j], phase) for phase in range(2)]
            assert sum(r["test_cells"] for r in pair) == int(
                (states[day][j] >= 0).sum()
            )
            rows[day] = pair
            print(
                name,
                day,
                [(r["error"], r["uniform"], round(r["inferred_m"], 3)) for r in pair],
            )
        report["scores"][name] = rows
    (HERE / "recession.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
