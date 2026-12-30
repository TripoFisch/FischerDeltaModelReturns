"""Independent observation of the native model, stopping just after the pass."""

import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import fdmr_py
import numpy as np
from fdmr_plugins.flooded.ground import load

root = Path(__file__).resolve().parents[3]
data = json.loads(
    (root / "tools/validation/flooded_ground/stage_ben.json").read_bytes()
)
assert data["station"] == "BEN"
ts, zs = np.array(data["values"]).T
start = datetime(2025, 1, 20, 8, tzinfo=UTC).timestamp()
end = datetime(2025, 2, 22, 21, tzinfo=UTC).timestamp()
dt = 300
steps = int((end - start) / dt)
times = np.arange(1, steps + 1) * dt + start
assert ts[0] <= start and ts[-1] >= end
levels = np.interp(times, ts, zs).tolist()
block = next(
    b
    for n, b in load(root / "regions/sf-bay-delta", None, date(2025, 1, 20))
    if n == "mccormack_williamson"
)
spec = list(block.spec())
spec[5] = [(0, f, c) for _, f, c in spec[5]]
initial = float(np.interp(start, ts, zs))
solver = fdmr_py.SaintVenant(
    1,
    [],
    [],
    [],
    [tuple(spec)],
    ([initial], [], [[initial]]),
    dt,
    steps,
    0.6,
    1e-6,
    [(0, levels)],
    [],
    [],
)
cells, faces, breaches = solver.block_layout(0)
v0 = np.sum(solver.block_water(0)[0])
rows = []
for t in times:
    solver.step([], [])
    if t >= end - 10800:
        volumes, passed = solver.block_water(0)
        through = sum(
            sign * q
            for (_, _, sign), q in zip(breaches, passed[len(faces) :], strict=True)
        )
        rows.append([t, through, volumes])
assert len(cells) == 627
print(len(rows), sum(rows[-1][-1]), through, v0)
(Path(sys.argv[1]) / "volumes.json").write_text(
    json.dumps(
        {"cells": cells, "nx": block.nx, "initial": v0, "rows": rows}, allow_nan=False
    )
    + "\n"
)
