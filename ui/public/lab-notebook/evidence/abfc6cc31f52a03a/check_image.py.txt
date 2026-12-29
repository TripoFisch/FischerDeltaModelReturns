"""Independent quantitative check on the outlying line using a single NAIP scene."""

from pathlib import Path

import numpy as np
import rasterio
import shapely as sh
from PIL import Image, ImageDraw
from rasterio.features import rasterize
from scipy import ndimage as nd
from shapely.ops import substring

import region_inputs as geo
from island_image import DATA
from read_gate_plot import lock, read, sha, write

LEVELS = (-0.1, 0.0, 0.1)
STEP = 3.0


def scan():
    info = read("flight")
    assert info["identity"] == lock("flight") and info["epsg"] == 32610
    for row in info["files"].values():
        source = DATA / row["name"]
        assert row["usable"] and sha(source) == row["sha256"]
    tile = DATA / info["files"]["tile"]["name"]
    with rasterio.open(tile) as src:
        assert src.count == 4 and src.shape == (1600, 1600)
        assert src.crs.to_epsg() == 32610 and src.res == (3.0, 3.0)
        assert np.allclose(src.bounds, info["bounds"], rtol=0.0, atol=0.01)
        colors = src.read().astype(float)
        valid = np.all(src.read_masks() > 0, axis=0)
        a = src.transform
        box = sh.box(*src.bounds)
        green, nir = colors[1], colors[3]
        valid &= green + nir > 0
        idx = (green - nir) / np.where(valid, green + nir, 1)
        return a, box, idx, valid, colors[:3].transpose(1, 2, 0).astype("uint8")


def profile(pixels, idx, valid, inverse):
    points = sh.line_interpolate_point(pixels, np.arange(STEP / 2, pixels.length, STEP))
    x, y = inverse * (sh.get_x(points), sh.get_y(points))
    x, y = x.astype("int32"), y.astype("int32")
    assert (x >= 2).all() and (y >= 2).all() and (x < 1598).all() and (y < 1598).all()
    a = idx[y, x]
    broad = nd.maximum_filter(np.where(valid, idx, -np.inf), footprint=disk(2))[y, x]
    report = {
        "m": pixels.length,
        "points": len(points),
        "valid": int(valid[y, x].sum()),
        "tests": {},
    }
    for t in LEVELS:
        pass0 = (a > t) & valid[y, x]
        pass1 = broad > t
        hits = {}
        for k, mask in [("center", pass0), ("within6", pass1)]:
            gaps = np.diff(np.r_[-1, np.where(mask)[0], len(mask)]) - 1
            hits[k] = {
                "fraction": float(mask.mean()),
                "longest_gap_m": float(max(gaps) * STEP),
            }
        report["tests"][str(t)] = hits
    return report


def disk(radius):
    y, x = np.mgrid[-radius : radius + 1, -radius : radius + 1]
    return x * x + y * y <= radius * radius


def check_connection(axis, mask, paint):
    # Search only the intended passage, including the approach disks.
    ends = [paint(sh.Point(axis.coords[i]).buffer(18.0)) for i in (0, -1)]
    allowed = paint(axis.buffer(60.0))
    report = {}
    for r in (0, 1, 2):
        use = mask if not r else nd.binary_closing(mask, structure=disk(r))
        p, n = nd.label(use & allowed, structure=np.ones((3, 3)))
        groups = [set(np.unique(p[v])) - {0} for v in ends]
        report[str(r * 3)] = {
            "components": n,
            "touching": [len(v) for v in groups],
            "joined": bool(groups[0] & groups[1]),
        }
    return report


def main():
    identity = lock("aircheck")
    a, box, idx, valid, rgb = scan()
    inverse = ~a

    def paint(shape):
        return rasterize(
            [shape.intersection(box)], out_shape=idx.shape, transform=a, dtype="uint8"
        ).astype(bool)

    intervals = read("intervals")
    assert intervals["lock"] == lock("intervals")
    net, raw, summary, verified = geo.network()
    assert summary == read("ownership")["verification"] and 442 in verified
    j = intervals["cases"]["original"]["channels"]["442"]["index"]
    assert net["elements"][j]["id"] == 442
    route = geo.tx(sh.LineString(net["lines"][j]))
    water = geo.bank()
    footprints = {}
    lines = {"native": raw[442]}
    images = {}
    for name in ("original", "full"):
        footprint = geo.joint(name, net)["full"]
        footprints[name] = footprint
        entry = intervals["cases"][name]["channels"]["442"]
        lo, hi = (row["chain_m"] for row in entry["exact"])
        middle = substring(route, lo, hi)
        assert abs(middle.length - entry["current"]["missing_wet"]) < 0.01
        assert box.covers(middle.buffer(60)) and box.covers(raw[442])
        lines[name] = middle
        lines[name + "_approachA"] = substring(route, lo - 120, lo)
        lines[name + "_approachB"] = substring(route, hi, hi + 120)
        wet = paint(water)
        bay = paint(footprint)
        support = {}
        for margin in (0, 15):
            r = int(margin / STEP)
            ref = {"both_open": bay & wet, "both_out": ~bay & ~wet}
            sample = {}
            for k, shore in ref.items():
                region = shore if r == 0 else nd.binary_erosion(shore, disk(r))
                values = idx[region & valid]
                assert len(values)
                sample[k] = {
                    "n": len(values),
                    "fraction": {str(t): float((values > t).mean()) for t in LEVELS},
                }
            diff = (
                sample["both_open"]["fraction"]["0.0"]
                - sample["both_out"]["fraction"]["0.0"]
            )
            sample["eligible"] = bool(
                diff >= 0.15 and min(sample[k]["n"] for k in ref) >= 500
            )
            sample["contrast"] = diff
            support[margin] = sample
        images[name] = {
            "reference": support,
            "links": {
                str(t): check_connection(middle, (idx > t) & valid, paint)
                for t in LEVELS
            },
        }
    reported = {key: profile(axis, idx, valid, inverse) for key, axis in lines.items()}
    # Retain the agency RGB for visual verification. Store all image derivatives privately.
    plain = Image.fromarray(rgb)
    overlay = plain.copy()
    pen = ImageDraw.Draw(overlay)
    for region, col in [
        (water, "#00cdfa"),
        (footprints["original"], "#ff5266"),
        (footprints["full"], "#f3a458"),
    ]:
        for part in sh.get_parts(region.boundary.intersection(box)):
            if part.geom_type == "LineString":
                pen.line([inverse * p for p in part.coords], fill=col, width=2)
    for part, col in [(route, "white"), (raw[442], "#e6ff00")]:
        pen.line([inverse * p for p in part.coords], fill=col, width=2)
    for p in (0, -1):
        x, y = inverse * lines["full"].coords[p]
        pen.ellipse((x - 10, y - 10, x + 10, y + 10), outline="#ffff68", width=3)
    files = {}
    for k, pic in (("raw", plain), ("joins", overlay)):
        path = DATA / ("berms-island-" + k + ".png")
        assert not path.exists()
        pic.save(path)
        files[path.name] = sha(path)
    write(
        "aircheck",
        {
            "identity": identity,
            "input": sha(Path("flight.json")),
            "ndwi": {"all": int(valid.size), "valid": int(valid.sum())},
            "files": files,
            "cases": images,
            "profiles": reported,
        },
    )
    print("profile and reference checks", len(reported), len(images))


if __name__ == "__main__":
    main()
