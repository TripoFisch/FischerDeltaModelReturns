"""Reconstruct the aggregation grid from the requested 3DEP rectangle."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from fdmr_plugins.flooded import KX, KY, ground, square_cells
from fdmr_runner.ground_build import CELL_DEG

REGION = Path("regions/sf-bay-delta")


def measure(block_name, block, box, mode):
    west, south, east, north = box
    dx, dy = square_cells(CELL_DEG, (north + south) / 2)
    cols, rows = round((east - west) / dx), round((north - south) / dy)
    group = round(block.dx / (KY * dy))
    assert (block.nx, block.ny) == (cols // group, rows // group)
    kx = dy * KY / dx
    lat0 = north - rows * dy
    assert abs(lat0 - block.lat0) < .000001 and abs(west - block.lon0) < .000001

    def target(c):
        return np.array([west + (c % block.nx + .5) * dx * group,
                         lat0 + (c // block.nx + .5) * dy * group])

    cells = np.flatnonzero(np.isfinite(block.bed))
    expected = np.array([target(c) for c in cells])
    old = np.array([block.where(int(c)) for c in cells])
    if mode == 'published':
        scale = ground.raster_longitude_m(REGION, block_name, block)
        points = np.array([block.where(int(c), longitude_m=scale) for c in cells])
    else:
        points = old
    dist = np.linalg.norm((points - expected) * [kx, KY], axis=1)
    mismatch = int(np.count_nonzero(dist > .5 * block.dx))
    face_error = []
    for k, j, xy in ground.face_points(block):
        c, side = block.breaches[k][1][j]
        offset = np.array([[-1., 0.], [1., 0.], [0., -1.], [0., 1.]])[side] * block.dx / 2
        face_error.append(np.linalg.norm((xy - target(c)) * [kx, KY] - offset))
    return dict(rows=rows, cols=cols, group=group, kx=kx, prior_kx=KX, count=len(cells),
                shift_median_m=float(np.median(dist)), max_shift_m=float(max(dist)),
                beyond_half_cell=mismatch, max_face_error_m=float(max(face_error)),
                order_sha256=hashlib.sha256(cells.astype('<i8').tobytes()).hexdigest())


if __name__ == '__main__':
    boxes = {item['name']: item['box'] for item in ground.config(REGION)['area']}
    print(json.dumps({name: measure(name, block, boxes[name], sys.argv[1])
                      for name, block in ground.load(REGION, False)}, indent=2, allow_nan=False))
