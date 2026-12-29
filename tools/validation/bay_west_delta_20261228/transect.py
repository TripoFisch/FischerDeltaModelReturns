"""Read a normal to the side branch at the gauge using the measured grid."""

import json
import zipfile

import numpy as np
import rasterio
from shapely.geometry import LineString, Point

from branches import BASE, HERE, M


def profile(tag):
    location = json.loads((HERE / "locations.json").read_bytes())[tag]
    with zipfile.ZipFile(BASE / "extract.zip") as z:
        data = json.loads(z.read("geometry.json"))
    i = next(i for i, e in enumerate(data["elements"]) if e["id"] == int(tag))
    line = LineString(list(zip(*M(*np.array(data["lines"][i]).T))))
    m = Point(*M(*location["gauge"]))
    p = line.interpolate(line.project(m))
    center = np.array(p.coords[0])
    unit = np.array(m.coords[0]) - center
    offset = float(np.linalg.norm(unit))
    normal = unit / offset
    x = np.arange(-350, 351, 10)
    xy = center + np.outer(x, normal)
    with rasterio.open(f"zip://{BASE / 'dem.zip'}!dem_delta_10m_20250312.tif") as f:
        bed = [float(v[0]) for v in f.sample(np.vstack([xy, m.coords[0]]))]
    assert abs(offset - location["distance"]) < 1e-5 and min(bed) > -100
    return {
        "x": x.tolist(),
        "bed": bed[:-1],
        "center": center.tolist(),
        "normal": normal.tolist(),
        "gauge": offset,
        "gauge_bed": bed[-1],
    }


if __name__ == "__main__":
    data = {k: profile(k) for k in ("274", "495")}
    (HERE / "transect.json").write_text(json.dumps(data, indent=2) + "\n")
    for k, t in data.items():
        print(
            k,
            t["gauge_bed"],
            [
                (x, round(z, 1))
                for x, z in zip(t["x"], t["bed"])
                if abs(x) <= 250 and not x % 20
            ],
        )
