"""Resolve the open mouth by an auditable nearest-axis partition on the survey DEM."""

import numpy as np
import rasterio
import shapely as sh
from bay_channel_shapes_20261228.survey import curve
from flow_truth import TRANSFORM, channels

from decker_io import DATES, HOME, ROOT, read, save
from terrain import PINS

LEVELS = np.linspace(0, 3, 25)
BINS = 20


def axes_and_pins(axes):
    """Keep survey headings except at the exact pin, where projection fixes the normal."""
    meta, axis = axes[495]
    stations = (np.arange(BINS) + 0.5) / BINS
    s, theta, _ = curve(axis, meta["width_m"])
    theta = np.interp(stations * axis.length, s, theta)
    normals = np.c_[-np.sin(theta), np.cos(theta)].tolist()
    centers = sh.get_coordinates(axis.interpolate(stations * axis.length)).tolist()
    pins = {}
    for tag in ("old", "register"):
        pin = sh.Point(TRANSFORM(*PINS[tag]))
        pos = axis.project(pin)
        origin = axis.interpolate(pos)
        offset = np.array(pin.coords[0]) - origin.coords[0]
        distance = np.linalg.norm(offset)
        nearest = min(axes, key=lambda k: axes[k][1].distance(pin))
        pins[tag] = {
            "fraction": pos / axis.length,
            "offset_m": distance,
            "nearest": nearest,
            "left": axis.offset_curve(1).distance(pin) < distance,
            "row": len(normals),
        }
        centers.append(origin.coords[0])
        normals.append(offset / distance)
    d = np.arange(-1200, 1201, 5)
    xy = (
        np.array(centers)[:, None, :] + np.array(normals)[:, None, :] * d[None, :, None]
    )
    return d, xy, pins


def section(level, d, z, attached):
    """Limit connected water at an island levee or neighbor's nearest-axis boundary."""
    wet = np.isfinite(z) & (z < level)
    valid = wet & attached
    k = int(np.argmin(abs(d)))
    if not valid[k]:
        return None
    left = right = k
    while left > 0 and valid[left - 1]:
        left -= 1
    while right < len(d) - 1 and valid[right + 1]:
        right += 1
    if left == 0 or right == len(d) - 1:
        return None
    h = level - z[left : right + 1]
    edge = [d[left] - 2.5, d[right] + 2.5]

    def share(x):
        cut = len(x) * 2 / 3
        return 1 - np.interp(cut, np.arange(len(x) + 1), np.r_[0, x.cumsum()]) / x.sum()

    a = 5 * h.sum()
    return {
        "bounds": edge,
        "width": edge[1] - edge[0],
        "artificial": [bool(wet[left - 1]), bool(wet[right + 1])],
        "area": a,
        "bank": a * share(h) / share(h ** (5 / 3)),
    }


def terrain():
    axes = channels()
    d, xy, pins = axes_and_pins(axes)
    locations = sh.points(xy)
    ownership = (
        np.argmin(
            np.stack(
                [sh.distance(locations, axes[k][1]) for k in (495, 494, 433, 434)]
            ),
            axis=0,
        )
        == 0
    )
    with rasterio.open(
        "zip://" + str(ROOT / "input/dem.zip") + "!dem_delta_10m_20250312.tif"
    ) as dem:
        assert dem.crs.to_epsg() == 26910 and dem.xy(0, 0) == (561980.0, 4297610.0)
        i = np.rint((4297610 - xy[:, :, 1]) / 10).astype(int)
        j = np.rint((xy[:, :, 0] - 561980) / 10).astype(int)
        y, x = i.min(), j.min()
        raw = dem.read(1, window=((y, i.max() + 1), (x, j.max() + 1)))
        z = raw[i - y, j - x].astype(float)
        z[abs(z) > 200] = np.nan
    rows = [
        [section(level, d, bed, part) for bed, part in zip(z, ownership, strict=True)]
        for level in LEVELS
    ]
    missing = [[k for k, v in enumerate(level) if v is None] for level in rows]
    supported = not any(missing)
    left = True
    receipt = read(HOME / "aug19-inventory.json")
    for tag, p in pins.items():
        p["bed"] = receipt["pins"][tag]["bed_navd88_m"]
        here = p["offset_m"]
        test, strip = [], []
        for values in rows:
            local = values[p["row"]]
            if local is None:
                continue
            a, b = local["bounds"]
            test.append(bool(a <= here <= b))
            strip.append(bool((here - a) / (b - a) >= 2 / 3))
        p["wet_levels"] = sum(test)
        p["left_levels"] = sum(strip)
        supported &= (
            len(test) == len(LEVELS)
            and all(test)
            and p["nearest"] == 495
            and p["left"]
            and p["bed"] < LEVELS[0]
        )
        left &= len(strip) == len(LEVELS) and all(strip)
    extent = {}
    for c in DATES:
        with np.load(HOME / f"{c}-stage.npz") as f:
            z = f["stage"]
        extent[c] = [z.min(), z.max()]
        supported &= z.min() >= LEVELS[0] and z.max() <= LEVELS[-1]
    out = {
        "pins": pins,
        "profile": rows,
        "no_section": missing,
        "levels": LEVELS.tolist(),
        "extent": extent,
        "supported": bool(supported),
        "supports_bank": bool(supported and left),
        "length": axes[495][0]["end_m"],
        "axis_length": axes[495][1].length,
    }
    save("ownership.json", out)
    print("supported", supported, left, pins, missing[0], missing[-1])
    return out


def coordinate(plan, tag, method):
    """Integrate 20 piecewise constant water areas. Normalize total inventory to the solved reach."""
    assert plan["supported"] and method in ("area", "bank")
    if method == "bank":
        assert plan["supports_bank"]
    pos = plan["pins"][tag]["fraction"]
    weight = np.clip(pos * BINS - np.arange(BINS), 0, 1)
    q = np.array([[s[method] for s in row[:BINS]] for row in plan["profile"]])
    assert np.all(q > 0) and np.isfinite(q).all()
    return plan["length"] * (q @ weight) / q.sum(axis=1)


if __name__ == "__main__":
    plan = terrain()
    if plan["supported"]:
        for method in ["area"] + (["bank"] if plan["supports_bank"] else []):
            for tag in ("old", "register"):
                values = coordinate(plan, tag, method)
                print(tag, method, values.min(), values[8], values.max())
