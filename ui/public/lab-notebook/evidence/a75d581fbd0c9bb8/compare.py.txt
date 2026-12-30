"""Read-only checks of surveys, centrelines and a one-metre parallel cross profile."""

import json
import sys
import hashlib
import numpy as np
from pyproj import Transformer
from rasterio.transform import Affine
from scipy.ndimage import map_coordinates

# Import survey loaders with the private DEM root. The previous study uses a
# different private directory and reads its location once on import.
from windows import WEST, EAST, SOUTH, NORTH, ROOT, HERE, POS, files
from strips import edges
from coverage import xmlpath
from coastal import NOAA_META, INDEX
from surveys import NOAA, endpoint

sys.argv[1] = sys.argv[2]
sys.path[:0] = [
    str(HERE.parent / p)
    for p in ("delta_flood_front_20261230", "new_hope_outlet_20261230")
]
from frame import imagery, inside, index as index, z, IDS, scale as scale, pixel_area
from terrain import x, y

tr = Transformer.from_crs(4326, 26910, always_xy=True)
back = Transformer.from_crs(26910, 4326, always_xy=True)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def array_id(a):
    return hashlib.sha256(np.ascontiguousarray(a, dtype="<i2").tobytes()).hexdigest()


def load():
    data = np.empty((NORTH - SOUTH, EAST - WEST), dtype="<i2")
    pieces = []
    fill = 0
    for a, b, token in edges():
        with np.load(ROOT / f"z-{a}.npz") as p:
            block = p["cm"]
            assert (
                block.dtype == "<i2"
                and block.shape == (b - a, EAST - WEST)
                and np.all(block != -32768)
            )
            assert p["err"] < 0.00501
            data[NORTH - b : NORTH - a] = block
            fill += block.size
            pieces.append(
                dict(
                    south=a,
                    north=b,
                    error=float(p["err"]),
                    token=token,
                    samples=int(block.size),
                    sha256_le_i16=array_id(block),
                )
            )
    assert fill == data.size
    return data, pieces


def summarize(value):
    a = np.asarray(value)
    return dict(
        n=int(a.size),
        median=float(np.median(a)),
        p05=float(np.percentile(a, 5)),
        p95=float(np.percentile(a, 95)),
        absolute_median=float(np.median(abs(a))),
        absolute_mean=float(np.mean(abs(a))),
    )


def north_profile(i, u, v):
    rows = []
    for prefix in ("profile", "north"):
        with np.load(ROOT / f"{prefix}{i}.npz") as p:
            x, y = ~Affine(*p["transform"]) * (u, v)
            assert int(p["crs"]) == (3717 if i == 0 else 26910)
            value = map_coordinates(p["z"], (y - 0.5, x - 0.5), order=1, cval=np.nan)
            rows.append(value.astype(float))
            url = str(p["url"])
    values = np.where(np.isfinite(rows[0]), rows[0], rows[1])
    if i == 0:
        values *= 1200 / 3937
    return values, url


def profile(data):
    first = np.asarray(tr.transform(*POS))
    centres = np.asarray(tr.transform(*imagery.CORNERS.T)).T
    nearest = np.argmin(np.linalg.norm(centres - first, axis=1))
    end = centres[nearest]
    length = float(np.linalg.norm(end - first))
    assert IDS[nearest] == 17531
    s = np.linspace(0, length, int(np.ceil(length)) + 1)
    points = first[:, None] + (end - first)[:, None] * s[None, :] / length
    u, v = points
    lon, lat = back.transform(u, v)
    row = (38.27 - lat) / 0.0001 - 0.5
    col = (lon + 121.51) / 0.0001 - 0.5
    coarse = map_coordinates(z, (row, col), order=1)
    fine = (
        map_coordinates(data, (NORTH - v - 0.5, u - WEST - 0.5), output=float, order=1)
        / 100
    )
    assert np.isfinite(fine).all()
    report = dict(
        start=POS,
        nearest_cell=int(IDS[nearest]),
        nearest=imagery.CORNERS[nearest].tolist(),
        length_m=length,
        count=len(s),
        surveys={},
    )

    def metrics(a):
        k = int(np.nanargmax(a))
        return dict(
            crest_m=float(a[k]),
            crest_location_m=float(s[k]),
            at_failure_m=float(a[0]),
            nearest_cell_m=float(a[-1]),
            mean_m=float(a.mean()),
        )

    report.update(
        service=metrics(coarse),
        ground=metrics(fine),
        ground_minus_service=summarize(fine - coarse),
    )
    for i in range(3):
        values, url = north_profile(i, u, v)
        ok = np.isfinite(values)
        out = dict(url=url, supported=int(ok.sum()))
        if ok.all():
            out.update(
                profile=metrics(values), difference_from_1m=summarize(values - fine)
            )
        if i == 2:
            assert ok.all() and np.max(abs(values - fine)) < 0.0051
        report["surveys"][str(i)] = out
    report["trace"] = [
        dict(
            distance_m=float(s[k]), service_m=float(coarse[k]), ground_m=float(fine[k])
        )
        for k in np.unique(np.r_[np.arange(0, len(s), 20), len(s) - 1])
    ]
    return report


def collect():
    data, pieces = load()
    u, v = tr.transform(x[inside], y[inside])
    assert np.all((WEST <= u) & (u < EAST) & (NORTH >= v) & (v > SOUTH))
    fine = data[np.floor(NORTH - v).astype(int), np.floor(u - WEST).astype(int)] / 100.0
    residual = fine - z[inside]
    report = dict(
        centre_difference_m=summarize(residual),
        pieces=pieces,
        profile=profile(data),
        area_m2=float(len(residual) * pixel_area),
        window=[WEST, SOUTH, EAST, NORTH],
        url=dict(
            noaa=NOAA,
            usgs=endpoint("Digital Elevation Model (DEM) 1 meter"),
            pointcloud=endpoint("Lidar Point Cloud (LPC)"),
            metadata=NOAA_META,
            index=INDEX,
        ),
        controls={},
        products={},
    )
    for name in ("dem.json", "lidar.json", "dem.html", "index.zip", "noaa.xml"):
        report["controls"][name] = sha(ROOT / name)
    report["controls"]["terrain.tif"] = sha(imagery.root / "terrain.tif")
    for name, item in files().items():
        path = ROOT / (name + ".xml")
        raw = path.read_text()
        assert "NAVD88" in raw and "in meters" in raw
        with (
            np.load(ROOT / (name + ".npz")) as x1,
            np.load(ROOT / (name + "-checks.npz")) as x2,
        ):
            native = int(x2["v"][:, 2].sum())
            overview = int(np.isfinite(x1["z"]).sum())
        report["products"][name] = dict(
            source=item["downloadURL"],
            metadata=xmlpath(name, item["downloadURL"]),
            metadata_sha256=sha(path),
            native_present=native,
            native_possible=972,
            overview_present=overview,
            overview_possible=3600,
            public_date=item["publicationDate"],
        )
    return report


def report(obj, path):
    body = json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path.exists():
        assert path.read_text() == body
    else:
        with path.open("x") as fp:
            fp.write(body)


if __name__ == "__main__":
    assert __debug__
    result = collect()
    print(result["centre_difference_m"])
    p = result["profile"].copy()
    p.pop("trace")
    print(p)
    report(result, HERE / "survey.json")
