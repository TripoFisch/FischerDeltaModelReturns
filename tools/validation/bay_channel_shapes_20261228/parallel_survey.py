"""Infer two non-overlapping lateral cross sections from the DWR terrain."""

import json

import numpy as np
import shapely as sh
from survey import HERE, sample, sources, utm

IDS = (228, 229, 230)


def transects(db, level):
    _, _, axes, dem = db
    table = []
    for ch in IDS:
        _r, line = axes[ch]
        p0, p1 = np.array([line.coords[0], line.coords[-1]])
        u = (p1 - p0) / np.linalg.norm(p1 - p0)
        # Face west-southwest. Positive offset is toward Union Island.
        normal = np.array([-u[1], u[0]])
        d = np.arange(-150, 151, 5)
        p = sh.get_coordinates(
            line.interpolate(line.length * np.linspace(0.025, 0.975, 40))
        )
        # Use the chord through this straight part of the canal. Keep
        # independent outer bank crests to exclude the adjacent polders.
        x, y = (p[:, :, None] + d[None, None, :] * normal[None, :, None]).transpose(
            1, 0, 2
        )
        for index, z in enumerate(sample(dem, x, y)):
            if not np.isfinite(z).all():
                continue

            def high(a, b, d=d, z=z):
                return int(np.argmax(np.where((d >= a) & (d <= b), z, -np.inf)))

            a, m, b = high(-130, -65), high(-30, 30), high(65, 130)
            if min(z[a], z[b]) < level:
                continue
            values = []
            for lo, hi in ((a, m), (m, b)):
                depth = np.maximum(level - z[lo : hi + 1].astype(float), 0.0)
                for power in (1, 5 / 3):
                    values.append(float(np.trapezoid(depth**power, dx=5)))
            if min(values) > 0:
                table.append(
                    {
                        "ch": ch,
                        "section": index,
                        "crest": float(z[m]),
                        "values": values,
                        "distance": [int(d[j]) for j in (a, m, b)],
                    }
                )
    # Length weighting avoids letting short reaches dominate.
    vals = []
    for c in IDS:
        x = [t["values"] for t in table if t["ch"] == c]
        assert len(x) >= 25
        vals.append(axes[c][0]["end_m"] * np.median(x, axis=0))
    area, conduct = np.sum(vals, axis=0).reshape(2, 2).T
    return {
        "area": (area / area.sum()).tolist(),
        "flow": (conduct / conduct.sum()).tolist(),
        "crest_above": sum(t["crest"] >= level for t in table),
        "rows": table,
    }


if __name__ == "__main__":
    db = sources()
    line = db[2][229][1]
    p0, p1 = np.array([line.coords[0], line.coords[-1]])
    u = (p1 - p0) / np.linalg.norm(p1 - p0)
    out = {}
    for name, position in [
        ("overlay", db[1]["VCU"]),
        ("plan", np.array(utm(-121.53, 37.870944))),
        ("bed_sample", np.array(utm(-121.5302, 37.8715))),
    ]:
        out[name] = {
            "offset_m": float((position - p0) @ [-u[1], u[0]]),
            "chainage_m": line.project(sh.Point(position), normalized=True)
            * db[2][229][0]["end_m"],
        }
    for level in (0, 1):
        r = transects(db, level)
        out[str(level)] = r
        print(level, r["area"], r["flow"], r["crest_above"], len(r["rows"]))
    (HERE / "canal-sections.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )
