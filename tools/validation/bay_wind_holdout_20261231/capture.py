"""Collect the exact WCOFS source frames needed to rebuild the control vectors."""
import argparse
import json
from pathlib import Path
import sys
import time
import urllib.request

import numpy as np

from fdmr_adapters import noaa_ofs
from fdmr_plugins.roms import fields
from fdmr_runner import coast
from fdmr_runner.native import Cycle

BASE = Path(__file__).resolve().parents[1]/"bay_native_wind_20261231"
sys.path.insert(0, str(BASE))
from axes import CYCLE, mapping
from gfs import HOUR, ORIGIN, digest, require


def bearing_error(g):
    """Compare the local XI tangent in true east/north with the archived grid angle."""
    a = np.radians(g.lat)
    de = np.cos(a)*np.gradient(np.unwrap(np.radians(g.lon), axis=1), axis=1)
    dn = np.gradient(a, axis=1)
    theta = np.arctan2(dn, de)
    residual = np.degrees(np.angle(np.exp(1j*(theta-g.angle))))
    require(np.isfinite(residual[g.mask]).all() and np.max(abs(residual[g.mask])) < .5,
            "XI-axis bearing does not match the reported grid angle")
    return dict(wet=int(g.mask.sum()), wet_min_deg=float(np.degrees(g.angle[g.mask]).min()),
                wet_max_deg=float(np.degrees(g.angle[g.mask]).max()),
                wet_max_error_deg=float(abs(residual[g.mask]).max()))


def headers(url, required):
    with urllib.request.urlopen(url+".das", timeout=25) as response:
        body = response.read(1_000_001)
    require(len(body) <= 1_000_000, "unexpected metadata size")
    content = body.decode("utf8")
    for part in required:
        require(part in content, "metadata missing "+part)
    return dict(url=url+".das", digest=digest(body), retrieved=int(time.time()))


def run(cycle, grid, output):
    c = Cycle(cycle/"versions/ours")
    m, g = mapping(c, grid)
    e, x = g.eta, g.xi
    require(c.reaches["bay"].entry["flow_source"].endswith("20261230T2100Z"), "wrong carrier")
    source = noaa_ofs.dap_url("wcofs", CYCLE, "f", 27)
    bay = noaa_ofs.dap_url("sfbofs", 1798664400, "f", 9)
    report = dict(
        bearing=bearing_error(g),
        wcofs=headers(source, ["surface_x_wind", "surface_y_wind", "angle between XI-axis and EAST",
                               "radians", "meter second-1", "ROMS/TOMS, Version 4.2"]),
        sfbofs=headers(bay, ["Eastward Wind Velocity", "Northward Wind Velocity"]),
        atmospheric_height="surface. Neither headline variable states a numeric height",
        code=digest(Path(__file__).read_bytes()), records=[])
    output.mkdir(mode=0o700, exist_ok=False)
    box = [(e[0], e[1]-1), (x[0], x[1]-1)]
    vectors = [(0, 0), *box]
    request = {"ocean_time": [(0, 0)], "Uwind": vectors, "Vwind": vectors, "angle": box,
               "lon_rho": box, "lat_rho": box, "mask_rho": box}
    reach = c.reaches["coast"]
    for lead in range(27, 73, 3):
        url = noaa_ofs.dap_url("wcofs", CYCLE, "f", lead)
        data, size = noaa_ofs.fetch_dap(url, request, retries=2, timeout=25)
        t = CYCLE + lead*HOUR
        require(t == coast.ROMS_EPOCH + float(data["ocean_time"][0]), "wrong UTC validity")
        lon = data["lon_rho"]
        np.testing.assert_allclose(np.where(lon > 180, lon-360, lon), g.lon, rtol=0., atol=1.e-6)
        np.testing.assert_allclose(data["lat_rho"], g.lat, rtol=0., atol=1.e-6)
        np.testing.assert_allclose(data["angle"], g.angle, rtol=0., atol=1.e-7)
        np.testing.assert_array_equal(data["mask_rho"] > .5, g.mask)
        raw = np.stack([data[k][0].astype(float) for k in ("Uwind", "Vwind")], axis=-1)
        original = digest(raw.tobytes())
        raw[(np.abs(raw)>1.e30).any(axis=-1)] = np.nan
        require(np.isfinite(raw[g.mask]).all(), "missing wet vector")
        file = output / (coast.stamp(t)+".npz")
        np.savez_compressed(file, wind_u=raw[:, :, 0], wind_v=raw[:, :, 1])
        day = reach.days["wind", coast.utc(t)[:10]]
        old = day.layout.frame(day.path.read_bytes(), list(day.layout.times).index(t))
        published = np.column_stack([old["wind_u"][0], old["wind_v"][0]])
        approx = m.at_nodes(raw.transpose(2, 0, 1)).T
        diff = np.linalg.norm(approx-published, axis=-1)
        require(diff.max() <= .001, "archive does not match raw grid source")
        corrected = np.stack(fields.earth_wind(raw[..., 0], raw[..., 1], g.angle), axis=-1)
        change = np.linalg.norm(raw[g.mask], axis=-1)-np.linalg.norm(corrected[g.mask], axis=-1)
        require(abs(change).max() <= 1.e-10, "wind speed changed")
        report["records"].append(dict(t=t, lead=lead, bytes=size, source=url, acquired=int(time.time()),
            latlon_digest=digest(data["lon_rho"].tobytes()+data["lat_rho"].tobytes()),
            angle_digest=digest(data["angle"].tobytes()), raw_vectors=original,
            file=file.name, sha256=digest(file.read_bytes()),
            speed_change_m_s=float(abs(change).max()), original_error_m_s=float(diff.max())))
    rows = report["records"]
    require(len(rows) == 16 and rows[0]["t"] == ORIGIN and rows[-1]["t"] == ORIGIN+45*HOUR,
            "unexpected source coverage")
    report["saved_at"] = int(np.ceil(time.time()))
    require(report["saved_at"] < ORIGIN, "late controlled source")
    with (output/"native-wind.json").open("x", encoding="utf8") as f:
        json.dump(report, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    print(report["bearing"], len(rows), max(x["original_error_m_s"] for x in rows), report["saved_at"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("cycle", "grid", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    run(args.cycle, args.grid, args.output)
