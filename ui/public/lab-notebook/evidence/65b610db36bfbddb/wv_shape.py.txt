"""Freeze the station-centered river outline from two existing 2022 crops."""

import numpy as np
from gl_source import CACHE, digest
from scipy import ndimage as ndi

from wv_common import BBOX, REFERENCE, SENSOR, SITE, put

Y, X = np.meshgrid(
    BBOX[3] - 5 - 10 * np.arange(160), BBOX[0] + 5 + 10 * np.arange(160), indexing="ij"
)
RAD = np.hypot(X - SITE[0], Y - SITE[1])


def layers(data):
    green = data["green"].astype(float)
    nir = data["nir"].astype(float)
    scl = data["scl"].repeat(2, axis=0).repeat(2, axis=1)
    assert green.shape == (160, 160) and nir.shape == scl.shape == green.shape
    contrast = (green - nir) / np.maximum(green + nir, 1.0)
    valid = (green > 0) & (nir > 0) & np.isin(scl, (4, 5, 6, 7))
    return (
        {
            "green": contrast > 0.0,
            "higher": contrast > 0.10,
            "lower": contrast > -0.10,
            "classified": scl == 6,
        },
        valid,
        scl,
    )


def training():
    result = {}
    for key, v in REFERENCE.items():
        meta = v["metadata"]
        assert meta["crs"] == 32610 and key.startswith("S2A_10SFJ_2022")
        assert (v["sites"]["GRL"]["x"], v["sites"]["GRL"]["y"]) == SITE
        p = CACHE["BIOCACHE"] / (key + ".npz")
        assert digest(p) == meta["sha256"]
        dx, _, x, _, dy, y = meta["affine"][:6]
        assert dx == 10 and dy == -10
        i, j = int((y - BBOX[3]) / 10), int((BBOX[0] - x) / 10)
        assert i % 2 == j % 2 == 0
        with np.load(p, allow_pickle=False) as z:
            result[key] = {
                k: z[k][i // step : (i + 160) // step, j // step : (j + 160) // step]
                for k, step in (("green", 1), ("nir", 1), ("scl", 2))
            }
    return result


def river():
    d = training()
    rows = {}
    hits = np.zeros_like(X, dtype=int)
    for key, data in d.items():
        masks, valid, _ = layers(data)
        votes = (masks["green"] & valid).astype(int) + (masks["classified"] & valid)
        hits += votes
        rows[key] = {"support": valid.sum(), "both": (votes == 2).sum()}
    # Two out of four spectral and classification votes. Bridge small
    # occlusions for defining a corridor, never for estimating mapped area.
    mask = hits >= 2
    close = ndi.binary_closing(mask, structure=np.ones((5, 5)))
    labels, n = ndi.label(close, structure=np.ones((3, 3)))
    nearby = close & (RAD < 100)
    assert nearby.any()
    choices = np.unique(labels[nearby])
    size = np.bincount(labels.ravel())
    tag = choices[np.argmax(size[choices])]
    core = labels == tag
    selected = core & mask
    distance = ndi.distance_transform_edt(~selected) * 10.0
    direction = {}
    for lower in range(-700, 700, 100):
        keep = selected & (Y >= SITE[1] + lower) & (Y < SITE[1] + lower + 100)
        direction[str(lower)] = {
            "pixels": keep.sum(),
            "median_x": np.median(X[keep]) if keep.any() else None,
        }
    central = selected & (RAD <= 700.0)
    output = {
        "site": SENSOR["coordinates"],
        "xy": SITE,
        "source": rows,
        "components": n,
        "nearby_components": len(choices),
        "closest_m": RAD[selected].min(),
        "area_m2": central.sum() * 100,
        "north_south_span_m": np.ptp(Y[central]),
        "east_west_span_m": np.ptp(X[central]),
        "by_northing": direction,
        "central_corridor_m2": {
            s: ((RAD <= 700) & (distance <= s)).sum() * 100 for s in (30, 60, 90)
        },
    }
    return output, distance, central


def chart(mask):
    cells = mask.reshape(40, 4, 40, 4).sum(axis=(1, 3))
    lines = []
    for j, row in enumerate(cells):
        lines.append(
            "".join(
                "@"
                if i == 20 and j == 20
                else "."
                if k == 0
                else "+"
                if k <= 6
                else "#"
                for i, k in enumerate(row)
            )
        )
    return lines


if __name__ == "__main__":
    stats, dist, river_mask = river()
    print(stats)
    print("\n".join(chart(river_mask)))
    put("corridor", stats | {"approximate_outline_40m": chart(river_mask)})
