"""Measured direction at the actual times of simulated source passage."""

import json
import sys
from pathlib import Path

import numpy as np
from cohorts import KEYS, STATIONS, cross, load
from delivery import summary
from observations import MAPS, SITES, read, screen


def pairing(y, q, z, keep):
    ok = keep & np.isfinite(q + y)
    n = int(ok.sum())
    row = {"quarters": int(keep.sum()), "matches": n, "passes": False}
    if not n:
        return row
    x, v, weights = q[ok], y[ok], z[ok]
    wrong = np.sign(x) != np.sign(v)
    fast = (abs(x) > 5) & (abs(v) > 5)
    ratio = float(abs(x).mean() / abs(v).mean()) if abs(v).sum() else None
    row.update(
        wrong=int(wrong.sum()),
        moving=int(fast.sum()),
        opposed=int((wrong & fast).sum()),
        gross_ratio=ratio,
        passes=bool(
            n >= 48
            and n >= 0.75 * keep.sum()
            and wrong.mean() <= 0.1
            and ratio is not None
            and 0.8 <= ratio <= 1.2
        ),
    )
    if weights.sum() > 0:
        row.update(
            wrong_weight=float(weights @ wrong / weights.sum()),
            model=float(weights @ x / weights.sum()),
            observed=float(weights @ v / weights.sum()),
        )
    return row


def run(w, x, p, folder):
    markers = load(folder / "cohorts.json")
    earlier = load(folder / "discharge.json")
    receipts = load(MAPS / "flow.json")["receipts"]
    book = {}
    for day in KEYS:
        m = markers[day]
        case, *_ = cross.prepare(day, w, x)
        _, water, _, _, g, h, _, clock = case
        with np.load(p / (day + ".npz")) as f:
            t, z = f["t"], f["base"]
        assert water == m["water"] and np.min(z) >= 0.0
        np.testing.assert_array_equal(t, m["issue"] + np.arange(1, int(m["hours"] * 4) + 1) * 900)
        ix = np.searchsorted(clock, t)
        np.testing.assert_array_equal(clock[ix], t)
        records, raw = read(x / "turner", day)
        assert all(v == receipts[k] for k, v in raw.items())
        matched, _ = screen(records, t)
        book[day] = {}
        for j, s in enumerate(STATIONS):
            c = z[:, j]
            assert all(m["sites"][s]["base"][k] == v for k, v in summary(c).items())
            code, distance = SITES[s]
            k = g.channel_ids.index(code)
            a, b = h.flow[ix, k, :].astype(float).T
            q = a + (b - a) * (distance * 0.3048 / g.net.length[k])
            y = matched[s, 20]
            on = c > 0.01
            rising = np.diff(c, prepend=0.0) > 0
            rows = {
                k: pairing(y, q, c, choose)
                for k, choose in (
                    ("pulse", on),
                    ("other", ~on),
                    ("rising", on & rising),
                    ("falling_or_steady", on & ~rising),
                )
            }
            assert (
                rows["pulse"]["matches"] + rows["other"]["matches"]
                == earlier[day]["sites"][s]["flow"]["all"]["n"]
            )
            book[day][s] = rows
    (folder / "direction.json").write_text(json.dumps(book, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
