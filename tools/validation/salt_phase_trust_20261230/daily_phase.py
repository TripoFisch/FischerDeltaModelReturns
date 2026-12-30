"""Check the previous common curve, then score daily dense targets."""

import json
from pathlib import Path
import sys

import numpy as np

from front import CASES
from freeze_shape import OLD, read, controls
from verify_delivery import write_rows
from phase_trust import NAMES

HERE = Path(__file__).resolve().parent


def daily(folder, reference):
    prior = json.loads(
        (HERE.parent / "salt_rank_transfer_20261230" / "receipts.json").read_bytes()
    )
    lock = json.loads((HERE / "receipts.json").read_bytes())
    index = controls()[0]
    locked = {}
    for c in CASES:
        f = read(folder / (c + ".npz"), lock[c]["lock"])
        old = read(reference / (c + ".npz"), prior[c]["lock"])
        for key in ("uniform", "rank", "common", "station", "t"):
            np.testing.assert_array_equal(f[key], old[key])
        locked[c] = f
    reports = []
    for c, f in locked.items():
        obs = read(OLD / "proof" / (c + "-match.npz"), index["cases"][c]["target"])
        np.testing.assert_array_equal(f["t"], obs["t"])
        for d in range(14):
            sl = slice(96 * d, 96 * (d + 1))
            values = obs["y"][sl]
            mask = np.isfinite(values)
            valid = (mask.sum(0) >= 0.8 * len(mask)) & np.isfinite(f["station"][0])
            for j in np.flatnonzero(valid):
                use = mask[:, j]
                y = values[:, j][use]
                station = f["station"][sl, j][use]
                r = dict(case=c, site=index["stations"][j], day=d + 1, readings=len(y))
                for key in ("uniform", "rank", *NAMES):
                    x = f[key][sl, j][use]
                    for tag, p in [(key, x), ("pair_" + key, 0.5 * (x + station))]:
                        r[tag] = float(np.mean((p - y) ** 2) ** 0.5)
                        r[tag + "_mae"] = float(np.mean(abs(p - y)))
                reports.append(r)
    write_rows(folder / "daily.csv", reports)
    print("daily", len(reports))
    for d in range(1, 15):
        r = [row for row in reports if row["day"] == d]
        print(
            d,
            len(r),
            *[
                round(float(np.mean([v["pair_" + name] for v in r])), 3)
                for name in ("uniform", "rank", *NAMES)
            ],
        )


if __name__ == "__main__":
    daily(Path(sys.argv[1]), Path(sys.argv[2]))
