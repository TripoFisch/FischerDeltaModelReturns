"""What floats, on our engine and on OpenDrift, on standard cases (issue #114).

    python tools/validation/spill_crosscheck/run.py OPENDRIFT_PYTHON

Each case is a parcel moved through a field whose answer is known exactly, on
our engine (fdmr_py.MeshParcels: the browser's own mesh tracer, its windage
and Stokes drift) and on OpenDrift's OceanDrift (Dagestad et al. 2018,
ref:dagestad2018), run as a separate program (theirs.py, in OPENDRIFT_PYTHON's
own environment: OpenDrift is GPL version 2 only, which cannot be combined
with our GPL-3 code, so it is only ever run beside it, specification 9.4). The same fields, wind and drift factor go to both, with
no diffusion. Writes results.json here and ui/public/spill_crosscheck.json for
the check page: each case's end point from each, its distance from the exact
answer, and their distance from each other.

Cases:
- `wind`: a uniform current, 0.2 m/s east, and a 10 m/s wind from the south,
  3% windage, 12 hours: the exact drift is (0.2, 0.3) m/s.
- `eddy`: a solid-body eddy turning once in 12 hours about a point 5 km from
  the release, no wind: it comes back to where it started.
- `stokes`: still water, a uniform surface Stokes drift of 0.05 m/s east, 12 hours.
Both run on one plane: an azimuthal equidistant projection (WGS84) about
(LAT0, LON0), our side's x and y. Stranding is not compared: OpenDrift
strands on a coastline it reads from a landmask, which the two models do not
share yet.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / "python"))

LAT0, LON0 = 37.75, -122.75  # the origin of OpenDrift's plane (theirs.py); any place does
SIZE, STEP = 60_000.0, 1_000.0  # a square 60 km a side, nodes every km
HOURS = 12
T0 = 1_800_000_000 // 3600 * 3600
PERIOD = 12 * 3600.0  # the eddy's turn
CASES = {
    "wind": {"current": "uniform", "u": 0.2, "v": 0.0, "wind": [0.0, 10.0], "windage": 0.03, "stokes": [0.0, 0.0],
             "start": [0.0, 0.0], "exact": [0.2 * HOURS * 3600, 0.3 * HOURS * 3600]},
    "eddy": {"current": "eddy", "centre": [5_000.0, 0.0], "wind": [0.0, 0.0], "windage": 0.0, "stokes": [0.0, 0.0],
             "start": [0.0, 0.0], "exact": [0.0, 0.0]},
    "stokes": {"current": "uniform", "u": 0.0, "v": 0.0, "wind": [0.0, 0.0], "windage": 0.0, "stokes": [0.05, 0.0],
               "start": [0.0, 0.0], "exact": [0.05 * HOURS * 3600, 0.0]},
}


def current(case: dict, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if case["current"] == "eddy":
        w = 2 * math.pi / PERIOD
        cx, cy = case["centre"]
        return -w * (y - cy), w * (x - cx)
    return np.full_like(x, case["u"]), np.full_like(x, case["v"])


def ours(case: dict, work: Path) -> list[float]:
    import fdmr_py

    n1 = int(SIZE / STEP) + 1
    xs, ys = np.meshgrid(np.arange(n1) * STEP - SIZE / 2, np.arange(n1) * STEP - SIZE / 2)
    x, y = xs.ravel(), ys.ravel()
    tri = []
    for j in range(n1 - 1):
        for i in range(n1 - 1):
            a, b, c, e = j * n1 + i, j * n1 + i + 1, (j + 1) * n1 + i + 1, (j + 1) * n1 + i
            tri += [a, b, c, a, c, e]
    n, steps = len(x), HOURS + 2
    u, v = current(case, x, y)
    day, wind = work / "day.fdf", work / "wind.fdf"
    fdmr_py.write_field_file(str(day), "test", 2, n, 1, steps, T0, 3600,
                             [("u", "m/s", False, np.tile(u, steps).tolist()), ("v", "m/s", False, np.tile(v, steps).tolist()),
                              ("level", "m", False, [0.0] * (n * steps))])
    fdmr_py.write_field_file(str(wind), "test:wind", 2, n, 1, steps, T0, 3600,
                             [("wind_u", "m/s", False, [case["wind"][0]] * (n * steps)), ("wind_v", "m/s", False, [case["wind"][1]] * (n * steps))])
    p = fdmr_py.MeshParcels(x.tolist(), y.tolist(), [20.0] * n, tri, [], [], [], float(T0), 1, 0.0)
    p.set_node_diffusivity([0.0] * n)
    p.load_day(str(day))
    p.load_wind(str(wind))
    if any(case["stokes"]):
        p.set_stokes([float(T0), float(T0 + steps * 3600)], [case["stokes"][0]] * 2, [case["stokes"][1]] * 2, [True] * n)
    w = case["windage"]
    assert p.add_floating(*case["start"], float(T0), w, w, False)
    p.step_to(float(T0 + HOURS * 3600))
    sx, sy, _, _ = p.states()[0]
    return [sx, sy]


def main(argv: list[str]) -> int:
    od_python = argv[0]
    # The method for the check page: the docstring's paragraph after its usage line.
    out = {"cases": {}, "hours": HOURS, "note": " ".join(__doc__.split("\n\n")[2].split())}
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)
        spec = {"cases": CASES, "lat0": LAT0, "lon0": LON0, "hours": HOURS, "t0": T0, "period": PERIOD}
        (work / "spec.json").write_text(json.dumps(spec))
        subprocess.run([od_python, str(HERE / "theirs.py"), str(work / "spec.json"), str(work / "theirs.json")], check=True)
        theirs = json.loads((work / "theirs.json").read_text())
        for name, case in CASES.items():
            a = ours(case, work)
            b = theirs[name]
            ex = case["exact"]
            out["cases"][name] = {
                "ours_m": [round(a[0], 1), round(a[1], 1)], "opendrift_m": [round(b[0], 1), round(b[1], 1)], "exact_m": ex,
                "ours_from_exact_m": round(math.dist(a, ex), 1), "opendrift_from_exact_m": round(math.dist(b, ex), 1),
                "ours_from_opendrift_m": round(math.dist(a, b), 1),
            }
            print(name, out["cases"][name])
    out["opendrift"] = theirs.get("version")
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "ui" / "public" / "spill_crosscheck.json").write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
