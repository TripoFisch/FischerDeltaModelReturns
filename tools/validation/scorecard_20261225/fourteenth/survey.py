"""Transects normal to the existing Carquinez alignment at 100 m spacing."""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from strait import LINE, SCALE
from support import DATA

ARCHIVE = DATA / "fourteenth" / "sill.npz"


def extract(path):
    import rasterio

    assert (
        sha256(path.read_bytes()).hexdigest()
        == "9bc14d6c5043510e27851e0de96feafaeafbc403dd41231d1daa07edf436519d"
    )
    x = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(LINE, axis=0) * SCALE, axis=1))]
    x -= x[6]
    along = np.arange(-8950, 5000, 100)

    def at(s):
        return np.column_stack([np.interp(s, x, c) for c in LINE.T])

    dx, dy = ((at(along + 1000) - at(along - 1000)) * SCALE).T
    normal = np.column_stack([-dy, dx]) / np.hypot(dx, dy)[:, None]
    off = np.arange(-1197.5, 1200, 5.0)
    ll = at(along)[:, None, :] + normal[:, None, :] * off[None, :, None] / SCALE
    with rasterio.open(path) as dem:
        a = dem.read(1)
        col, row = (~dem.transform) * tuple(ll.transpose(2, 0, 1))
        assert (
            0 <= col.min() <= col.max() < dem.width
            and 0 <= row.min() <= row.max() < dem.height
        )
        bed = a[row.astype(int), col.astype(int)].astype(float) - 0.969
        assert np.isfinite(bed).all() and bed.min() > -100
    np.savez_compressed(
        ARCHIVE, along=along, across=off, center=at(along), normal=normal, bed=bed
    )


def profiles():
    with np.load(ARCHIVE) as a:
        z = a["bed"]
        mid = z.shape[1] // 2
        assert np.all(z[:, mid] < 0)
        left = np.logical_and.accumulate(z[:, mid - 1 :: -1] < 0, axis=1)[:, ::-1]
        right = np.logical_and.accumulate(z[:, mid:] < 0, axis=1)
        return np.where(np.column_stack((left, right)), z, 0.0).reshape(7, 20, -1)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        extract(Path(sys.argv[1]))
    for i, zz in enumerate(profiles(), 19):
        a = (-zz).sum(1) * 5
        print(
            i,
            "bed range",
            np.round(zz.min(1)[[0, 10, -1]], 1),
            "sill",
            round(zz.min(1).max(), 2),
            "area",
            int(a.min()),
            int(a.mean()),
            int(a.max()),
        )
