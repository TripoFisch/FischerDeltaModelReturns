"""Inspect independent DEM check points, preserving location and support."""

import sys
import pypdf
import re
import numpy as np
from scipy.ndimage import map_coordinates

from report import Requests, paths
from compare import (
    load,
    sha,
    tr,
    back,
    IDS,
    imagery,
    z,
    HERE,
    ROOT,
    WEST,
    EAST,
    NORTH,
    SOUTH,
    POS,
    report,
    scale,
)

FT = 1200 / 3937


def points(online=False):
    (url, label) = list(paths())[1]
    fh = Requests(url, 22668820, label, online)
    doc = pypdf.PdfReader(fh)
    rows = []
    for page in range(43, 49):
        text = doc.pages[page - 1].extract_text()
        if page in (43, 46):
            assert "EPSG 3717" in text and "NAVD88 (GEOID12B) US Survey Feet" in text
        assert "Known Z DEM Z" in text
        for line in text.splitlines():
            if not re.search(r"\b\d{6}\.\d", line):
                continue
            vals = line.split()
            x, y, h, p, dz = map(float, vals[-5:])
            label_id = "_".join(vals[:-5])
            assert re.fullmatch("[23][0-9]{3}(_[A-Z])?", label_id)
            assert abs(abs(p - h) - abs(dz)) < 0.0011
            rows.append(
                dict(
                    id=label_id,
                    kind="VVA" if page > 45 else "NVA",
                    page=page,
                    x=x,
                    y=y,
                    field_m=h * FT,
                    published_dem_m=p * FT,
                    difference_m=(p - h) * FT,
                )
            )
    params = {str(i): sha(ROOT / (label + f"-{i}.bin")) for i in sorted(fh.blocks)}
    assert len(rows) == len(set(r["id"] for r in rows)) == 143
    return rows, dict(
        url=url, blocks=params, bytes_per_block=fh.unit, pypdf=pypdf.__version__
    )


def run(online=False):
    rows, src = points(online)
    data, _ = load()
    block = imagery.BLOCK
    cells = np.array(tr.transform(*imagery.CORNERS.T)).T
    site = np.array(tr.transform(*POS))
    out = dict(source=src, regional={}, interior=0, inside_window=[])
    for k, n in [("VVA", 68), ("NVA", 75)]:
        offsets = np.asarray([r["difference_m"] for r in rows if r["kind"] == k])
        assert len(offsets) == n
        error = np.mean(offsets**2) ** 0.5
        assert abs(error - {"VVA": 0.162, "NVA": 0.051}[k]) < 0.001
        out["regional"][k] = dict(
            n=n,
            rmse_m=float(error),
            absolute_p95_m=float(np.percentile(abs(offsets), 95)),
        )
    for row in rows:
        u, v = row["x"], row["y"]
        lon, lat = back.transform(u, v)
        if not (WEST <= u < EAST and SOUTH <= v < NORTH):
            continue
        assert -121.51 <= lon <= -121.41 and 38.19 <= lat <= 38.27
        i = int(np.floor((lon - block.lon0) * scale / block.dx))
        j = int(np.floor((lat - block.lat0) * 111000 / block.dx))
        member = bool(
            0 <= i < block.nx and 0 <= j < block.ny and i + j * block.nx in IDS
        )
        out["interior"] += int(member)
        x0 = np.array([u, v])
        dist = np.linalg.norm(cells - x0, axis=1)
        shifts = np.array([[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1]])
        rows_fine = NORTH - v - 0.5 + shifts[:, 1]
        cols_fine = u - WEST - 0.5 + shifts[:, 0]
        fine = (
            map_coordinates(data, (rows_fine, cols_fine), order=1, output=float) / 100
        )
        coarse = map_coordinates(
            z,
            (
                (38.27 - lat) / 0.0001 - 0.5 + shifts[:, 1],
                (lon + 121.51) / 0.0001 - 0.5 + shifts[:, 0],
            ),
            order=1,
        )
        row.update(
            interior=member,
            lon=lon,
            lat=lat,
            distance_to_failure_m=float(np.linalg.norm(x0 - site)),
            nearest_centre_m=float(dist.min()),
            nearest_cell=int(IDS[dist.argmin()]),
            survey_minus_field_m=(fine - row["field_m"]).tolist(),
            coarser_minus_field_m=(coarse - row["field_m"]).tolist(),
        )
        out["inside_window"].append(row)
    return out


if __name__ == "__main__":
    assert __debug__
    result = run(online="fetch" in sys.argv)
    print(result["regional"], result["interior"])
    for row in result["inside_window"]:
        print(
            row["id"],
            row["interior"],
            row["nearest_centre_m"],
            row["field_m"],
            row["survey_minus_field_m"][0],
            row["coarser_minus_field_m"][0],
        )
    report(result, HERE / "points.json")
