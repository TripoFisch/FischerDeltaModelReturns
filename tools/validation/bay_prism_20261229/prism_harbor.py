"""Verify that a second mouth segment is a sheltered, inland body of water."""

import numpy as np
from scipy.ndimage import label

from prism_domain import (
    EXTENDED,
    GRID,
    PIXEL,
    STORE,
    THROAT,
    Grid,
    checksum,
    dump,
    join,
    patches,
    shoreline,
    stations,
)

EXTRA = {
    "harbor": (THROAT, 37.838),
    "midway": (Grid(mouth=EXTENDED.mouth + 1200), 37.85),
}


def contact(g, limit, depth):
    z = np.isfinite(depth) & (depth > 0.1)
    rows, cols = np.nonzero(z[:, : g.gate_index])
    lat = g.geo(rows, cols)[1]
    z[rows[lat < limit], cols[lat < limit]] = False
    ids, total = label(z)
    x, y = GRID.transform(-122.427, 37.915)
    seed = ids[int((y - g.south) // PIXEL), int((x - g.west) // PIXEL)]
    assert seed > 0
    mask = ids == seed
    assert not mask[:, 0].any()
    iy = np.arange(len(mask))
    lat = g.geo(iy, np.full_like(iy, g.gate_index))[1]
    gate = mask[:, g.gate_index] & (lat >= 37.77) & (lat < min(limit, 37.845))
    assert np.all(~mask[gate, g.gate_index - 1])
    east_lat = g.geo(iy, np.full_like(iy, g.size[1] - 1))[1]
    east = mask[:, -1] & (east_lat >= 38.03) & (east_lat <= 38.06)
    bands = np.nonzero(gate)[0]
    # Every step of the newly created western boundary must end on land.
    west_end = mask[:, : g.gate_index]
    edge = np.nonzero(west_end)
    coastal_escape = np.count_nonzero(g.geo(*edge)[1] < limit)
    assert not coastal_escape
    return (
        mask,
        gate,
        east,
        {
            "gate_segments": int((np.diff(bands) > 1).sum() + 1) if len(bands) else 0,
            "first_latitude": float(lat[bands[0]]),
            "last_latitude": float(lat[bands[-1]]),
            "ocean_leak": int(coastal_escape),
            "components": int(total),
        },
    )


def run(name, water, data):
    g, limit = EXTRA[name]
    depth = data["depth"]
    mask, gate, east, report = contact(g, limit, depth)
    ids, stats = patches(mask, 10, False)
    i, j = np.nonzero(mask)
    r = ids[mask]
    n = np.bincount(r)
    cells = n * PIXEL**2
    volumes = np.bincount(r, weights=depth[mask]) * PIXEL**2
    centers = np.column_stack([np.bincount(r, weights=z) / n for z in g.xy(i, j)])
    assert np.all(cells > 0) and np.all(volumes > 0)
    assert cells.sum() == mask.sum() * PIXEL**2
    np.testing.assert_allclose(
        volumes.sum(), np.sum(depth[mask]) * PIXEL**2, rtol=1e-12, atol=0
    )
    faces = join(g, ids, depth, gate, east, 10)
    rec = stations(g, water, ids, depth)
    file = STORE / (name + ".npz")
    np.savez_compressed(
        file, cells=cells, volume=volumes, centers=centers, ids=ids, **faces
    )

    def edge(ix):
        return {
            "width_m": int(faces["width"][ix].sum()),
            "section_m2": float(faces["section"][ix].sum()),
        }

    return {
        **report,
        **stats,
        "spacing": 600,
        "mouth_easting_m": g.mouth,
        "wet_m2": int(cells.sum()),
        "volume_m3": float(volumes.sum()),
        "mouth": edge(faces["a"] < 0),
        "east": edge(faces["b"] < 0),
        "sha256": checksum(file),
        "stations": rec,
        "usable": bool(
            report["gate_segments"] == 1
            and east.any()
            and all(rec[q]["accepted"] for q in rec if q.startswith("941"))
        ),
    }


if __name__ == "__main__":
    data = dict(np.load(STORE / "extended.npz"))
    water = shoreline()
    result = {name: run(name, water, data) for name in EXTRA}
    dump("harbor", result)
    for name, r in result.items():
        print(
            name,
            r["usable"],
            r["gate_segments"],
            r["mouth"],
            r["first_latitude"],
            r["last_latitude"],
        )
