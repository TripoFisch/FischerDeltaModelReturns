"""Field support and minimum storage. NAVD88 elevation is a surface, not bathymetry."""

import json, numpy as np
from scipy.ndimage import label, minimum_filter, distance_transform_edt, binary_erosion
from pyproj import Transformer
from tide_gate import profile, fill
from dutch_storage import geometry, project
from dutch_cut import ANCHORS
from sherman import SCR, HERE, save
import shapely as sh
from region_review import CASES, csv_rows


def isolated(z, bins, centers, t):
    result = []
    for stage in (0.0, 0.5, 1.0, 1.5, 2.0):
        base = z <= stage
        width = distance_transform_edt(base) * 2
        for trim in [0, 4, 10]:
            components, n = label(width > trim)
            ref = components[centers["section"]]
            ok = (components == ref) & (ref > 0)
            row = dict(stage=stage, erosion_m=trim, reference=int(ref > 0))
            for k, (a, b) in centers.items():
                row[k] = int(ok[a, b])
                row[k + "_vicinity"] = int(ok[a - 10 : a + 11, b - 10 : b + 11].any())
            for k, v in bins.items():
                row[k + "_m2"] = 4 * int((ok & v).sum())
            result.append(row)
    csv_rows("dutch-openings", result)
    return result


def preflight():
    z, t, rc, bins, centers, marks, both, poly = profile()
    lines, _, _, _, widths, at, _ = geometry()
    evidence = isolated(z, bins, centers, t)
    center = centers["west_ditch"]
    # Follow the connected visible path between the measured shore and
    # first separate land within this parcel, without going around the levee.
    level = -0.35
    output = {}
    wet = z <= level
    anchors = [
        (k, at(*ANCHORS[k])) for k in ("west_ditch", "deep_mouth", "gilbert_entry")
    ]
    row, col = np.indices(z.shape)
    x, y = t * (col + 0.5, row + 0.5)
    for k, (a, b) in anchors:
        line = lines[274][1]
        d = line.project(sh.Point(a, b), normalized=True)
        p = line.interpolate(d, normalized=True)
        output[k] = dict(
            e=a,
            n=b,
            projected_fraction=d,
            remaining_m=(1 - d) * 3658.8192,
            lateral_m=p.distance(sh.Point(a, b)),
        )
    west = poly["west"]
    direct = sh.contains_xy(west.buffer(55.0), x, y)
    candidates, n = label(wet & direct)
    rr, cc = center
    boxes = candidates[rr - 10 : rr + 11, cc - 10 : cc + 11]
    a = np.unique(boxes[boxes > 0])
    if len(a) == 0:
        raise ValueError("no inlet")
    parent = next(
        (v for v in a if (np.count_nonzero((candidates == v) & bins["west"]) > 300)),
        None,
    )
    arc = (candidates == parent) & bins["west"]
    assert arc.any()
    path = np.hypot(x - x[center], y - y[center])
    ix = np.unravel_index(np.argmin(np.where(arc, path, np.inf)), z.shape)
    portal = (x[ix], y[ix])
    output.update(
        visible_west_m2=int(arc.sum()) * 4,
        portal_m=list(portal),
        omitted_connector_m=path[ix],
    )
    # Evaluate lower-bound tidal volume against the same connected stage curves.
    ref = json.loads((HERE / "dutch-lidar-connected.json").read_text())
    steps = [v for v in ref["steps"] if v["adjacency"] == 4 and v["stage_m"] >= 0.2]
    levelcurve = np.array([v["stage_m"] for v in steps])
    trials = []
    for c in CASES:
        with np.load(SCR / (c + "-dutch-stage.npz")) as a:
            assert a["names"].tolist()[-2] == "west"
            stage = a["z"]
        for value in (0.0, 0.10, -0.10):
            for kk, position in enumerate(
                ["model", "DWR", "USGS", "upstream", "junction", "west", "branch"]
            ):
                h = stage[:, kk] + value
                assert h.min() >= 0.2 and h.max() <= 3
                for parcel, mask in bins.items():
                    storage = [q[parcel]["volume_above_surface_m3"] for q in steps]
                    openwater = mask & wet & both["positive"][rc]
                    low_area = 4 * int(openwater.sum())
                    volume = np.interp(h, levelcurve, storage)
                    trials.append(
                        dict(
                            case=c,
                            position=position,
                            offset=value,
                            parcel=parcel,
                            hmin=h.min(),
                            hmax=h.max(),
                            hmean=h.mean(),
                            low_area_m2=low_area,
                            frac_above15=(h >= 1.5).mean(),
                            min_m3=volume.min(),
                            max_m3=volume.max(),
                            deeper05_m3=volume.min() + low_area * 0.5,
                            deeper10_m3=volume.min() + low_area,
                            range_m3=np.ptp(volume),
                            half_exchange_m3=0.5 * abs(np.diff(volume)).sum(),
                        )
                    )
    csv_rows("dutch-prism", trials)
    save("dutch-mouth.json", output)
    print(output)
    return z, t, bins, portal, x, y


if __name__ == "__main__":
    preflight()
