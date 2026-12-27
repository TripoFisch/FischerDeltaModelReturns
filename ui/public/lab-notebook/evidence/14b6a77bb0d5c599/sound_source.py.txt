"""Screen all six Puget Sound gauge locations before any temperature forecast test."""
import argparse
from pathlib import Path
import sys
import tomllib
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import MONTHS, axes, checked, coops, distance, instant, month_summary, original_time, read, save

OUTER = ("9444900", "9449880")
INSIDE = ("9447130", "9446484", "9445958", "9446807")
TIDAL = HERE.parents[2] / "regions/puget-sound/tidal.toml"


def station(folder, refs, site, pos):
    info, = read(folder / f"{site}-meta.json")["stations"]
    assert info["id"] == site and info["sensors"]["units"] == "meters"
    sensor = info["sensors"]["sensors"]
    water = [x for x in sensor or [] if x["name"] == "Water Temperature"]
    assert len(water) <= 1
    datum = read(folder / f"{site}-datums.json")
    assert datum["units"] == "meters"
    levels = {k["name"]: k["value"] for k in datum["datums"]}
    immersion = None
    if water:
        s, = water
        assert s["refdatum"] == "MLLW" and s["elevation"] < 0
        immersion = levels["MSL"] - levels["MLLW"] - s["elevation"]
    months = {}
    for m in MONTHS:
        checks = {}
        for suffix in ("hour", "six"):
            name = f"{site}-{m}-{suffix}.json"
            url = refs[name]["url"]
            query = parse_qs(urlsplit(url).query)
            assert query["begin_date"] == [m+"01"] and query["end_date"] == [m+("31" if m.endswith("08") else "25")]
            values, log = coops(read(folder/name), site, url, hourly=suffix == "hour")
            checks[suffix] = log
            if values:
                break
        months[m] = dict(**month_summary(m, values), checks=checks)
    lat, lon = info["lat"], info["lng"]
    offset = distance(lat, lon, pos[site]["lat"], pos[site]["lon"]) if site in pos else None
    ok = sum(months[m]["adequate"] for m in MONTHS[:-1]) >= 3 and months["202612"]["adequate"]
    return dict(lat=lat, lon=lon, name=info["name"], comparison_offset_m=offset, listed=sensor is not None,
                thermometer=water[0] if water else None, immersion_m=immersion, epoch=datum["epoch"],
                msl=levels["MSL"], mllw=levels["MLLW"], months=months, advance=ok)


def forecast(root, month, ref, gauges):
    import h5py
    import numpy as np

    cycle = instant(f"2026-{month[-2:]}-01T03:00Z")
    ready = original_time(ref)
    assert cycle < ready < ref["retrieved"]
    assert ref["url"].endswith(f"/sscofs.t03z.{month}01.stations.forecast.nc")
    with h5py.File(root/f"sscofs-{month}01-03.nc") as f:
        times = axes(f, cycle)
        codes = [b"".join(s).decode().strip() for s in f["name_station"]]
        pts = list(zip(f["lat"][:].tolist(), f["lon"][:].tolist(), strict=True))
        matches = {}
        for site, g in gauges.items():
            near = sorted((distance(g["lat"], g["lon"], lat, lon), i) for i, (lat, lon) in enumerate(pts))
            d, j = near[0]
            layers = f["siglay"][:, j]
            h = float(f["h"][j])
            assert h > 0 and np.all(np.diff(layers) < 0) and -1 < min(layers) < max(layers) < 0
            heights = h + f["zeta"][:, j].astype(float)
            z = g["immersion_m"]
            assert np.all(np.isfinite(heights)) and min(heights) > 0
            valid = z is not None and np.all((-layers[0]*heights <= z) & (z <= -layers[-1]*heights))
            # Generic station names such as NOAA occur repeatedly and cannot prove identity.
            matches[site] = dict(nearest_m=d, code=codes[j], index=j, lat_lon=list(pts[j]),
                                 unique=codes.count(codes[j]) == 1, next_code=codes[near[1][1]],
                                 next_m=near[1][0], bathymetry_m=h, sigma=layers.tolist(),
                                 bracketed=bool(valid), within=d <= 500)
        use = [t for t in times if t > ready]
        return dict(cycle=cycle, modified=ready, first=use[0], end=times[-1], hours=len(use), matches=matches)


def audit(folder, root):
    refs = checked(folder, "fetch.jsonl")
    points = {r["site"]: r for r in tomllib.loads(TIDAL.read_text("utf8"))["stations"]}
    assert tuple(points) == INSIDE
    gauges = {s: station(folder, refs, s, points) for s in OUTER+INSIDE}
    records = checked(root, "netcdf.jsonl")
    forecasts = {m: forecast(root, m, records[f"sscofs-{m}01-03.nc"], gauges) for m in MONTHS[-2:]}
    return dict(gauges=gauges, forecasts=forecasts, receipts=refs | records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("previous", type=Path)
    args = p.parse_args()
    result = audit(args.folder, args.previous)
    save(HERE/"inventory.json", result)
    for site, g in result["gauges"].items():
        print(site, [v["present"] for v in g["months"].values()], g["advance"], g["immersion_m"])
