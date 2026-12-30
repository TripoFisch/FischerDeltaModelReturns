"""Disambiguate empty overview levels with small direct native-pixel probes."""

import numpy as np
from windows import setup, open_source, files, ROOT, EAST, WEST, SOUTH, NORTH
from rasterio.windows import Window

if __name__ == "__main__":
    for name, item in files().items():
        dest = ROOT / (name + "-checks.npz")
        if dest.exists():
            continue
        with setup(), open_source(item["downloadURL"]) as r:
            a = max(SOUTH, r.bounds.bottom) + 80
            b = min(NORTH, r.bounds.top) - 80
            cells = []
            for x in np.linspace(WEST + 80, EAST - 80, 4):
                for y in np.linspace(a, b, 3):
                    row, col = r.index(x, y)
                    z = r.read(
                        1, window=Window(col - 4, row - 4, 9, 9), masked=True
                    ).filled(np.nan)
                    good = np.isfinite(z)
                    cells.append(
                        [
                            x,
                            y,
                            int(good.sum()),
                            np.mean(z[good]) if good.any() else np.nan,
                        ]
                    )
            print(name, "support", sum(c[2] for c in cells), flush=True)
            with dest.open("xb") as f:
                np.savez(f, v=np.array(cells))
