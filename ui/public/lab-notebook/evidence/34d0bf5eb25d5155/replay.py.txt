"""Run only the gauge-driven block. The old radar products are excluded."""

import hashlib
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import fdmr_py
import numpy as np
from fdmr_plugins.flooded.ground import load

root = Path(__file__).resolve().parents[3]
rf = root / "tools/validation/flooded_ground/stage_ben.json"
block = next(
    b
    for n, b in load(root / "regions/sf-bay-delta", None, date(2025, 1, 20))
    if n == "mccormack_williamson"
)
ts, zs = np.array(json.loads(rf.read_bytes())["values"], float).T[:2]
t0 = int(datetime(2025, 1, 20, 8, tzinfo=UTC).timestamp())
t1 = int(datetime(2025, 3, 16, tzinfo=UTC).timestamp())
DT = 300
steps = (t1 - t0) // DT
assert np.all(np.diff(ts) > 0) and np.isfinite(zs).all()
level = np.interp(t0 + DT * np.arange(1, steps + 1), ts, zs).tolist()
spec = list(block.spec())
spec[5] = [(0, faces, crest) for _, faces, crest in spec[5]]
k = len(spec[5])
start = float(np.interp(t0, ts, zs))
_, _, e, _ = fdmr_py.saint_venant_run(
    1,
    [],
    [],
    [],
    [tuple(spec)],
    ([start], [], [[start]]),
    DT,
    steps,
    12,
    0.6,
    1e-6,
    [(0, level)],
    [],
    [],
)
# Elements exclude the initial row. Verify the clock against direct.py.
assert len(e) == steps // 12
rows = [
    [t0 + r * 3600, np.interp(t0 + r * 3600, ts, zs), row[k], sum(row[:k])]
    for r, row in enumerate(e, 1)
]
summary = {
    "links": k,
    "dx": block.dx,
    "forcing_sha256": hashlib.sha256(rf.read_bytes()).hexdigest(),
    "native_sha256": hashlib.sha256(
        next(Path(fdmr_py.__file__).parent.glob("fdmr_py*.so")).read_bytes()
    ).hexdigest(),
    "first_s": int(ts[0]),
    "last_s": int(ts[-1]),
    "max_gap_s": int(np.diff(ts).max()),
    "peak": max(rows, key=lambda row: row[2]),
}
print(summary)
(Path(sys.argv[1]) / "hourly.json").write_text(
    json.dumps({"metadata": summary, "rows": rows}, allow_nan=False) + "\n"
)
