"""Capture forecast vectors, masks and orientation for a separate seven-day check."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time

import numpy as np

from fdmr_adapters import noaa_ofs
from fdmr_runner import coast
from fdmr_runner.native import Cycle

from axes import mapping
from gfs import digest, require

FIRST = int(datetime(2026, 12, 9, 3, tzinfo=timezone.utc).timestamp())
GRID = ("lon_rho", "lat_rho", "angle", "mask_rho")


def fetch(cycle, grid, out):
    _, g = mapping(Cycle(cycle/"versions/ours"), grid)
    out.mkdir(mode=0o700, exist_ok=False)
    pair = [(g.eta[0], g.eta[1]-1), (g.xi[0], g.xi[1]-1)]
    wind = [(0, 0), *pair]
    want = {**{k: pair for k in GRID}, "ocean_time": [(0, 0)], "Uwind": wind, "Vwind": wind}
    checks = {}
    for i in range(7):
        issue = FIRST + i*86400
        for lead in range(3, 25, 3):
            target = issue + lead*3600
            url = noaa_ofs.dap_url("wcofs", issue, "f", lead)
            values, n = noaa_ofs.fetch_dap(url, want, retries=2, timeout=22)
            require(coast.ROMS_EPOCH+float(values["ocean_time"][0]) == target, "incorrect forecast time")
            lon = values["lon_rho"]
            np.testing.assert_allclose(np.where(lon > 180, lon-360, lon), g.lon, rtol=0., atol=1e-6)
            np.testing.assert_allclose(values["lat_rho"], g.lat, rtol=0., atol=1.e-6)
            np.testing.assert_allclose(values["angle"], g.angle, rtol=0., atol=1e-7)
            np.testing.assert_array_equal(values["mask_rho"] > .5, g.mask)
            # Preserve the raw grid frame used by the existing box cache.
            clean = {}
            for src, field in [("Uwind", "wind_u"), ("Vwind", "wind_v")]:
                component = values[src][0].astype(float)
                clean[field] = np.where(np.abs(component) > 1.e30, np.nan, component)
            file = out / (coast.stamp(target)+".npz")
            np.savez_compressed(file, **clean)
            checks[file.name] = dict(file=digest(file.read_bytes()), issue=issue, target=target, lead=lead,
                                     url=url, bytes=n, acquired_at=int(time.time()),
                                     angle=digest(values["angle"].tobytes()))
        print("Verified", len(checks), flush=True)
    require(len(checks) == 56, "incomplete source cohort")
    with (out/"sources.json").open("x", encoding="utf8") as handle:
        json.dump(checks, handle, indent=2, sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "grid", "out"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    fetch(a.cycle, a.grid, a.out)
