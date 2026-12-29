"""Public basin elevation and channel surveys. No post-2022 gauge record."""

import datetime
import json
import sys
from urllib.parse import urlencode

import numpy as np
import pyproj
import rasterio
from rasterio.features import geometry_mask
from shapely import transform
from shapely.geometry import shape

from archive_rain import STATIONS
from gauges_rain import CFS, CRE, loc, read, series
from supply import fetch, save
from training import NATURAL


def collect():
    records = {}
    geom = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?"
    fields = {
        "bbox": "-123.8,39.8,-121.2,41.2",
        "bboxSR": "4326",
        "imageSR": "4326",
        "size": "900,525",
        "format": "tiff",
        "pixelType": "F32",
        "renderingRule": json.dumps({"rasterFunction": "None"}),
        "f": "image",
    }
    rec = fetch(geom + urlencode(fields), "elevation.tif", 3800000)
    records["terrain"] = rec
    print("DEM", rec["status"], rec.get("bytes"))
    for key in NATURAL:
        site = "USGS-" + STATIONS[key]
        points = f"https://api.water.usgs.gov/nldi/linked-data/nwissite/{site}/navigation/UM/flowlines?distance=140&f=json"
        records[key + "-path"] = fetch(points, key + "-path.json", 3000000)
        survey = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?"
        query = urlencode(
            {
                "monitoring_location_id": site,
                "datetime": "2000-01-01/2022-12-31",
                "f": "json",
                "limit": 5000,
            }
        )
        records[key + "-survey"] = fetch(survey + query, key + "-survey.json", 4200000)
        print(
            key,
            records[key + "-path"]["status"],
            records[key + "-survey"]["status"],
            flush=True,
        )
    save("survey-sources.json", records)


def speeds(ledger, key, q95):
    raw = json.loads(loc(ledger[key + "-survey"]).read_bytes())["features"]
    assert len(raw) < 5000
    values = []
    for record in raw:
        p = record["properties"]
        assert p["monitoring_location_id"] == "USGS-" + STATIONS[key]
        if not p.get("channel_flow") or not p.get("channel_velocity"):
            continue
        t = datetime.datetime.fromisoformat(p["time"])
        assert 2000 <= t.year <= 2022
        assert (
            p["channel_flow_unit"] == "ft^3/s" and p["channel_velocity_unit"] == "ft/s"
        )
        q, v = float(p["channel_flow"]) * CFS, float(p["channel_velocity"]) * 0.3048
        if q > 0.5 and v > 0.01:
            values.append((q, v))
    assert len(values) > 15
    q, v = np.array(values).T
    b, inter = np.polyfit(np.log(q), np.log(v), 1)
    assert 0 < b <= 1
    speed = np.exp(inter) * np.clip(q95, q.min(), q.max()) ** b
    return {
        "surveys": len(values),
        "qspeed": np.exp(inter),
        "exponent": b,
        "q95": q95,
        "min_flow": q.min(),
        "max_flow": q.max(),
        "at_flood_m_s": speed,
    }


def terrain():
    surveys = read("survey-sources")
    source = read("basin-sources")
    projection = pyproj.Transformer.from_crs(4326, 5070, always_xy=True)
    with rasterio.open(loc(surveys["terrain"])) as relief:
        assert (
            relief.count == 1
            and relief.crs.to_epsg() == 4326
            and relief.dtypes[0] == "float32"
        )
        dem = relief.read(1)
        assert 0 < dem.min() < dem.max() < 5000
        affine = relief.transform
    grid = series("fit")[0]
    high = np.quantile(np.array(list(grid.values()))[:, CRE], 0.95, axis=0)
    out = {}
    for j, name in enumerate(NATURAL):
        poly = shape(
            json.loads(loc(source[name + "-map"]).read_bytes())["features"][0][
                "geometry"
            ]
        )
        zone = geometry_mask([poly], out_shape=dem.shape, transform=affine, invert=True)
        alt = dem[zone]
        levels = np.quantile(alt, [0.05, 0.25, 0.5, 0.75, 0.95]).tolist()
        bands = np.asarray(read("training")["daymet_elevation_m"][name])
        nearest = np.argmin(abs(alt[:, None] - bands), axis=1)
        weights = np.bincount(nearest, minlength=3) / len(alt)
        lengths = []
        for channel in json.loads(loc(surveys[name + "-path"]).read_bytes())[
            "features"
        ]:
            line = shape(channel["geometry"]).intersection(poly)
            lengths.append(
                transform(line, projection.transform, interleaved=False).length
            )
        length = sum(lengths)
        speed = speeds(surveys, name, high[j])
        travel = 0.5 * length / (5 / 3 * speed["at_flood_m_s"]) / 3600
        assert 10000 < length < 140000 and 0 < travel < 100
        out[name] = {
            "mainstem_m": length,
            "segments": len(lengths),
            "elevation_percentiles": levels,
            "elevation_samples": len(alt),
            "daymet_weights": weights.tolist(),
            "velocity": speed,
            "mean_hours": travel,
        }
        print(
            name,
            round(length / 1e3),
            np.round(levels),
            weights,
            round(travel, 2),
            speed,
        )
    save("terrain.json", out)


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        terrain()
