"""Prepare one raw volumetric day for a controlled browser test, alongside the old public geometry."""
import hashlib
import json
from pathlib import Path
import sys

import fdmr_py
import numpy as np
from fdmr_plugins.flooded import ground
from stages import REGION, experiment

web = Path(sys.argv[1])
web.mkdir(exist_ok=True)
path = Path(sys.argv[2])
pins = Path(__file__).resolve().parent.parent / "water_support_20261230" / "inputs.json"
geo = json.loads(path.read_bytes())
dig = hashlib.sha256(path.read_bytes()).hexdigest()
assert dig in pins.read_text()
npools = len(geo["pools"])
pool = {p["id"]: i for i, p in enumerate(geo["pools"])}
nn = len(geo["nodes"])
steps = 241
n = nn + npools
vol = np.full((steps, n), np.nan)
vol[:, nn:] = 1.e4
ground_ix = []
truth = np.zeros((steps, npools), dtype=bool)
stages = json.loads(Path(__file__).with_name("stages.json").read_bytes())
for name, b in ground.load(REGION):
    ids = [pool[f"{name}:{c}"] for c in np.flatnonzero(np.isfinite(b.bed))]
    ground_ix.extend(ids)
    result = experiment(name, b, "overtop", web / name)
    assert result == stages[name]["overtop"], name
    water = np.load(web / f"{name}.npy")
    vol[:, nn + np.asarray(ids)] = water
    truth[:, ids] = water > b.dx**2*.01
zero = [0.] * (steps*n)
# Volume and EC are diagnostics. The EC index tests pool identity, not salt skill.
test = [("volume", "m3", False, vol.ravel().tolist()), ("export", "m3/s", False, zero),
        ("withdrawal", "m3/s", False, zero), ("ec", "uS/cm", False, np.tile(np.arange(n), steps).tolist())]
fdmr_py.write_field_file(str(web / "pulse.fdf"), "delta:nodes", 1, n, 1, steps, 0, 300, test)
fixture = dict(g=geo["pools"], n=nn, ground=ground_ix, sha256=dig,
               steps={str(t): np.flatnonzero(truth[t]).tolist() for t in [0, 12, 36, 60, 96, 120, 180, 240]})
(web / "pulse.json").write_text(json.dumps(fixture, allow_nan=False, default=int))
print("Fixture", len(ground_ix), nn, npools)
