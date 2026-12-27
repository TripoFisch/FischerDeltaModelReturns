"""Check NYOFS station file headers, cycles and axes without reading environmental outcomes."""

from datetime import datetime, timezone
from pathlib import Path
import sys
from xml.etree import ElementTree

from harbor_tendency import HERE, read, save
from intake_columbia import checked, instant, utc

MONTHS = ("01", "04", "07", "10")
BASE = "https://www.ncei.noaa.gov/thredds/"
PRODUCT = "model-nyofs-files/2025/"
FIELDS = {"zeta": "Water Surface Elevation", "air_u": "Eastward Air Velocity",
          "air_v": "Northward Air Velocity", "u": "Eastward Water Velocity",
          "v": "Northward Water Velocity", "w": "Vertical Water Velocity"}


def header(path, cycle):
    from scipy.io import netcdf_file

    with netcdf_file(str(path), "r", mmap=False) as nc:
        assert nc.title == b"Forecast: Coarse Grid, Station"
        created = datetime.strptime(nc.creation_date.decode().strip(), "%Y-%m-%d %H:%M:%S  00:00")
        created = int(created.replace(tzinfo=timezone.utc).timestamp())
        axes = nc.variables
        hours = axes["time"]
        assert hours.units == b"days since 2008-01-01  0:00:00 00:00"
        # Single precision days since 2008 incur up to ~21 seconds of rounding.
        times = [instant("2008-01-01T00:00Z") + float(t) * 86400 for t in hours[:]]
        assert len(times) == 541
        assert all(abs(t - cycle - 360 * i) < 22 for i, t in enumerate(times))
        variables = {k: v.long_name.decode() for k, v in axes.items() if k != "time" and "time" in v.dimensions}
        fields = {k: variables[k] for k in sorted(variables)}
        points = {}
        for i, row in enumerate(axes["stationnames"][:]):
            name = b"".join(row).decode().strip()
            if name in ("Battery, NY", "Sandy Hook,", "Bergen Pt"):
                points[name] = dict(lat=float(axes["lat"][i]), lon=float(axes["lon"][i]),
                                    bottom_m=float(axes["depth"][i]))
        return dict(cycle=utc(cycle), created=utc(created), horizon_hours=54, step_minutes=6,
                    count=len(times), station_count=nc.dimensions["station"], positions=points,
                    fields=fields, variables=sorted(axes))


def capture(folder):
    refs = checked(folder, "fetch.jsonl")
    results, found = {}, {}
    for month in MONTHS:
        catalog = f"month{month}.xml"
        assert refs[catalog]["url"] == f"{BASE}catalog/{PRODUCT}{month}/catalog.xml"
        tree = ElementTree.parse(folder / catalog)
        paths = [tag.get("urlPath", "") for tag in tree.findall(".//{*}dataset")]
        paths = sorted(p for p in paths if p.endswith(f".2025{month}05.stations.forecast.nc"))
        found[month] = paths
        for hour in ("17", "23"):
            name = f"nyofs.t{hour}z.2025{month}05.stations.forecast.nc"
            path = f"{PRODUCT}{month}/{name}"
            assert path in paths and refs[name]["url"] == BASE + "fileServer/" + path
            cycle = instant(f"2025-{month}-05T{hour}:00Z")
            results[name] = header(folder / name, cycle)
    return dict(receipts=refs, catalogue=found, headers=results)


def check(report):
    assert set(report["catalogue"]) == set(MONTHS)
    assert len(report["headers"]) == 8
    for name, item in report["headers"].items():
        assert name in report["receipts"] and item["fields"] == FIELDS
        assert item["variables"] == sorted([*FIELDS, "time", "stationij", "stationnames", "lon", "lat",
                                            "depth", "sigma"])
        assert item["cycle"] < item["created"] and item["station_count"] == 45
        assert set(item["positions"]) == {"Battery, NY", "Sandy Hook,", "Bergen Pt"}


if __name__ == "__main__":
    path = HERE / "nyofs.json"
    report = capture(Path(sys.argv[1])) if len(sys.argv) == 2 else read(path)
    check(report)
    save(path, report)
    print("Checked eight station forecasts. No water temperature variable.")
