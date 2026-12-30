"""Independent cross sections at fixed positions on the three nominated lines."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
from scipy.ndimage import label
from shapely import box
from terrain import DEM, LINES, axes, digest
from water import CASES


def section(raster, line, fraction, z):
    d = line.length * fraction

    def pt(s):
        return np.asarray(line.interpolate(s).coords[0])

    v = pt(d + 60) - pt(d - 60)
    xy = pt(d) + np.arange(-800, 801, 10)[:, None] * np.array(
        [-v[1], v[0]]
    ) / np.linalg.norm(v)
    raw = np.array([row[0] for row in raster.sample(xy)], float)
    marks, _ = label((abs(raw) < 200) & (raw < z))
    tag = marks[80]
    if not tag:
        return {"issue": "dry or missing"}
    if tag in (marks[0], marks[-1]):
        return {"issue": "clipped"}
    part = marks == tag
    return {"width": int(part.sum() * 10), "area": float(10 * (z - raw[part]).sum())}


def run(inputs, x):
    assert digest(inputs / "dem.zip") == DEM and digest(inputs / "extract.zip") == LINES
    lines = axes(inputs / "extract.zip", box(550000, 4100000, 700000, 4300000))
    nets = [dict(np.load(x / "turnerfork" / (day + ".npz"))) for day in CASES]
    out = {}
    with (
        ZipFile(inputs / "dem.zip") as f,
        rasterio.io.MemoryFile(f.read("dem_delta_10m_20250312.tif")) as mem,
        mem.open() as raster,
    ):
        for code in (161, 31, 173):
            line = lines[code]
            pos = list(nets[0]["codes"]).index(code)
            l, a, w, p = [
                float(np.median([n[key][pos] for n in nets]))
                for key in ("length", "area", "width", "perimeter")
            ]
            ratio = line.length / l
            rs = {}
            for stage in (1.0, 1.5, 2.0):
                sections = [section(raster, line, j / 8, stage) for j in range(1, 8)]
                good = [s for s in sections if "issue" not in s]
                row = {"sections": sections, "count": len(good)}
                if good:
                    wet, width = [
                        np.array([r[k] for r in good]) for k in ("area", "width")
                    ]
                    perimeter = (width + 2 * wet / width) * p / (w + 2 * a / w)
                    row.update(
                        storage=float(ratio * np.mean(width / w)),
                        inertia=float(ratio * np.mean(a / wet)),
                        drag=float(
                            ratio
                            * np.mean(
                                (a / wet) ** 2
                                * ((a / p) / (wet / perimeter)) ** (4 / 3)
                            )
                        ),
                    )
                rs[str(stage)] = row
            out[str(code)] = {
                "trace": line.length,
                "length": l,
                "area": a,
                "width": w,
                "perimeter": p,
                "stages": rs,
            }
    return out


def review(out):
    for code, metric, direction in (
        ("161", "drag", -1),
        ("31", "inertia", 1),
        ("173", "storage", -1),
    ):
        b = out[code]
        rows = list(b["stages"].values())
        ok = all(s["count"] >= 6 and (s[metric] - 1) * direction > 0 for s in rows)
        print(
            code,
            metric,
            round(b["trace"] / b["length"], 4),
            [(s["count"], round(s.get(metric, 0.0), 4)) for s in rows],
            ok,
        )


if __name__ == "__main__":
    if len(sys.argv) == 4:
        result = run(Path(sys.argv[1]), Path(sys.argv[2]))
        Path(sys.argv[3]).write_text(
            json.dumps(result, indent=1, allow_nan=False) + "\n"
        )
    else:
        result = json.loads(Path(__file__).with_name("sections.json").read_bytes())
    review(result)
