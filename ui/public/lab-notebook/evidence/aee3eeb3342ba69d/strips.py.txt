"""Download the declared survey window in narrow strips and retain centimetres.
This file is only an acquisition step. It never processes actual water labels.
"""

import numpy as np
from windows import setup, open_source, files, ROOT, EAST, WEST, NORTH, SOUTH
from rasterio.windows import from_bounds


def edges():
    for y0, y1, token in [(SOUTH, 4230000, "y423"), (4230000, NORTH, "y424")]:
        for a in range(y0, y1, 500):
            yield a, min(a + 500, y1), token


if __name__ == "__main__":
    assert __debug__
    for name, item in sorted(files().items()):
        if "Sacramento" not in name:
            continue
        assert "NAVD88" in (ROOT / (name + ".xml")).read_text()
        with setup(), open_source(item["downloadURL"]) as src:
            assert src.crs.to_epsg() == 26910 and src.res == (1, 1)
            for a, b, token in edges():
                if token not in name:
                    continue
                file = ROOT / f"z-{a}.npz"
                if file.exists():
                    continue
                w = from_bounds(WEST, a, EAST, b, src.transform)
                assert (w.height, w.width) == (b - a, EAST - WEST)
                z = src.read(1, window=w, masked=True).filled(np.nan)
                ok = np.isfinite(z)
                assert ok.any() and np.abs(z[ok]).max() < 150
                cm = np.rint(np.where(ok, z * 100.0, -32768)).astype("<i2")
                err = np.max(np.abs(cm[ok].astype(float) * 0.01 - z[ok]))
                assert err < 0.00501
                with file.open("xb") as f:
                    np.savez_compressed(f, cm=cm, err=err)
                print(
                    a, b, cm.size, int(ok.sum()), err, file.stat().st_size, flush=True
                )
