"""Screen network centerlines using terrain, two summer scenes and visual references.

Pixel fractions describe map support only. SCL is a separate classification
of the same scene. DEM elevations are not water depths.
"""

import os, zipfile, json, itertools
from pathlib import Path

from satellite import ROOT, SCENES, np, rasterio
import pyproj
import shapely.geometry as sg
from rasterio.warp import reproject, Resampling
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
IN = Path(os.environ["RESEARCH"]) / "input"
XY = pyproj.Transformer.from_crs(4326, 32610, always_xy=True)
ROUTES = (
    281,
    282,
    283,
    284,
    285,
    286,
    295,
    296,
    297,
    299,
    300,
    301,
    51,
    52,
    53,
    435,
    436,
)
MOUTHS = ((-121.785, 38.0268), (-121.7775, 38.0283), (-121.763, 38.0309))


def geometry():
    with zipfile.ZipFile(IN / "extract.zip") as z:
        src = json.loads(z.read("geometry.json"))
    lines = {
        e["id"]: (e, sg.LineString(list(zip(*XY.transform(*zip(*l))))))
        for e, l in zip(src["elements"], src["lines"])
        if e["id"] in ROUTES
    }
    assert set(lines) == set(ROUTES)
    return lines


def terrain(shape, t):
    out = np.full(shape, np.nan, dtype="float32")
    with rasterio.open(
        "zip://" + str(IN / "dem.zip") + "!dem_delta_10m_20250312.tif"
    ) as ds:
        reproject(
            rasterio.band(ds, 1),
            out,
            dst_transform=t,
            dst_crs="EPSG:32610",
            dst_nodata=np.nan,
            resampling=Resampling.nearest,
        )
        assert ds.crs.to_epsg() == 26910
    return out


def observe(name, receipt):
    s = np.load(ROOT / (name + ".npz"))
    # Earth Search marks both selected COGs as already offset-adjusted.
    # Applying the catalog -0.1 again would make most dark pixels negative.
    import hashlib

    meta = receipt["selected"][name]
    for field in s:
        assert (
            hashlib.sha256(s[field].tobytes()).hexdigest()
            == meta["fields"][field]["sha256"]
        )
    scl = s["scl"].repeat(2, 0).repeat(2, 1)
    g, n = s["green"].astype(float), s["nir"].astype(float)
    ok = (g > 0) & (n > 0) & np.isin(scl, [4, 5, 6])
    ratio = (g - n) / np.maximum(g + n, 1)
    rgb = np.dstack([s[k] for k in ["red", "green", "blue"]]).astype(float)
    rgb = np.uint8(255 * np.sqrt(np.clip(rgb / 2500, 0, 1)))
    return ok, {"positive": ratio > 0, "strong": ratio > 0.2, "water": scl == 6}, rgb


def record(arr):
    return (
        [round(float(n), 3) for n in np.nanpercentile(arr, [10, 50, 90])]
        if np.isfinite(arr).any()
        else None
    )


def longest_gap(ok):
    return max((len(list(g)) for v, g in itertools.groupby(ok) if not v), default=0)


def run():
    lines = geometry()
    receipt = json.loads((ROOT / "scenes.json").read_text())
    a, b = [receipt["selected"][name]["transform"] for name in SCENES]
    assert a == b
    tr = rasterio.Affine(*a[:6])
    scenes = [observe(name, receipt) for name in SCENES]
    terrain_z = terrain(scenes[0][0].shape, tr)
    valid = scenes[0][0] & scenes[1][0]
    both = {k: scenes[0][1][k] & scenes[1][1][k] for k in scenes[0][1]}
    support = both["positive"] & valid
    dist_to_water = distance_transform_edt(~support) * 10
    wet_half_width = distance_transform_edt(support) * 10

    def pixel(x, y):
        return (~tr) * (x, y)

    img = Image.fromarray(scenes[0][2])
    p = ImageDraw.Draw(img)
    from matplotlib.font_manager import findfont

    font = ImageFont.truetype(findfont("DejaVu Sans"), 14)
    outcome = {}
    for n in ROUTES:
        e, l = lines[n]
        samples = np.arange(5, l.length, 10)
        xy = [pixel(*l.interpolate(s).coords[0]) for s in samples]
        cc, rr = np.floor(xy).astype(int).T
        assert (
            0 <= rr.min()
            and rr.max() < valid.shape[0]
            and cc.min() >= 0
            and cc.max() < valid.shape[1]
        )

        def sel(f):
            return f[rr, cc]

        m = sel(valid)

        def frac(f):
            return round(float(np.mean(sel(f)[m])), 4) if m.any() else None

        z = sel(terrain_z)
        outcome[n] = dict(
            from_node=e["up"],
            to_node=e["down"],
            survey_m=round(l.length),
            represented_m=round(e["end_m"] - e["start_m"]),
            width_m=e["width_m"],
            bottom_m=e["bottom_m"],
            pixels=len(samples),
            joint_valid=int(m.sum()),
            open_fraction={k: frac(f) for k, f in both.items()},
            dem_m_p10_median_p90=record(z),
            negative_m=10 * int(np.sum(z < 0)),
            longest_nonnegative_m=10 * longest_gap(~(z >= 0)),
            unsupported_m=10 * longest_gap(~m | sel(support)),
            nearest_open_m=record(sel(dist_to_water)[m]),
            open_radius_m=record(sel(wet_half_width)[m]),
        )
        print(
            n,
            len(samples),
            int(m.sum()),
            frac(both["positive"]),
            frac(both["strong"]),
            frac(both["water"]),
            record(z),
            outcome[n]["unsupported_m"],
        )
        p.line(xy, fill="#ffdc41", width=2)
        p.text(
            xy[len(xy) // 2],
            str(n),
            anchor="mm",
            fill="white",
            font=font,
            stroke_width=2,
            stroke_fill="black",
        )
    for ll in MOUTHS:
        x, y = pixel(*XY.transform(*ll))
        p.ellipse([x - 8, y - 8, x + 8, y + 8], outline="#ff645e", width=3)
    # This is a local inspection image. Third-party pixels are not redistributed.
    img.save(ROOT / "overlay.png")
    result = dict(
        sources=receipt,
        aerial=json.loads((ROOT / "aerial.json").read_text()),
        routes=outcome,
    )
    (D / "habitat.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
