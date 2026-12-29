"""Same unforced Saint-Venant route, with a new Central Bay section output."""

import json
from pathlib import Path

import fdmr_py
import numpy as np
from shapely.geometry import LineString

from corridor import forcing
from forecast_strait import STORE
from river import SITES
from sections import LINES
from sequence import custom, ramp
from shore import PROJ, geodata, metadata
from support_strait import dump


def map_meter():
    wet, _ = geodata()
    stations = metadata()
    out = {}
    for site, route in (("s08010", 0), ("s06010", 3)):
        m = stations[site]
        p = [m["lon"], m["lat"]]
        q = LINES[route][-1]
        segment = LineString([PROJ.transform(*p), PROJ.transform(*q)])
        out[site] = {
            "meter": p,
            "route": q,
            "distance_m": segment.length,
            "dry_m": segment.difference(wet).length,
        }
    return out


def replay(day, inflow):
    # Same solver, steps and initial state as response.py. Retain the two
    # section velocities. Verify the original three columns at every step.
    assert all(inflow[s]["eligible"] for s in SITES)
    qs, qj = [inflow[s]["mean_m3_s"] for s in SITES]
    hours = 48 if day.startswith("202412") else 336
    wave, weight = ramp(forcing(day, hours, 144)[1], 24)
    z = wave[::2]
    fac = weight[2::2]
    nodes, channels = custom("extended")
    initial = (
        [float(z[0])] * nodes,
        [([float(z[0])] * len(c[4]), [0.0] * len(c[4])) for c in channels],
        [],
    )
    sv = fdmr_py.SaintVenant(
        nodes,
        channels,
        [],
        [],
        [],
        initial,
        900.0,
        len(fac),
        0.6,
        1e-7,
        [(0, z[1:].tolist())],
        [(7, (qs * fac).tolist()), (8, (qj * fac).tolist())],
        [],
        [],
        [],
    )
    sv.set_solver_options(threads=1)
    records = []
    for i in range(len(fac)):
        sv.step([], [])
        if i + 1 < (120 - 80) * 4:
            continue
        levels = sv.node_levels()

        def velocity(section):
            _, flow, area = sv.channel(section)[:3]
            return flow[-1] / area[-1]

        records.append([levels[4], levels[5], velocity(3), levels[1], velocity(0)])
    trace = np.array(records)
    assert trace.shape == ((80 + hours) * 4 + 1, 5) and np.isfinite(trace).all()
    gold = np.load(STORE / f"response-{day}.npz")["extended"]
    np.testing.assert_allclose(trace[:, :3], gold, atol=1e-12, rtol=0)
    np.savez_compressed(
        STORE / f"shoal-{day}.npz", s06010=trace[:, [0, 2]], s08010=trace[:, 3:5]
    )
    return {
        "points": len(trace),
        "maximum_difference": float(abs(trace[:, :3] - gold).max()),
        "velocity_low_high": [float(trace[:, 4].min()), float(trace[:, 4].max())],
    }


def main():
    drivers = json.loads(Path("dwr-fixed.json").read_bytes())
    drivers.update(json.loads(Path("inland-drivers.json").read_bytes()))
    assert len(drivers) == 35
    checks = {"support": map_meter(), "replay": {}}
    print(checks["support"])
    for day in sorted(drivers):
        checks["replay"][day] = replay(day, drivers[day])
    dump("shoal-audit", checks)


if __name__ == "__main__":
    main()
