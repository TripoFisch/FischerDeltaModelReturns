"""Separate the observation operator from a change to the water being modeled."""

import numpy as np

from replay_tide import CASES, EMM, HERE, PRIOR, save
from tidal_scores import get


def run():
    rows = {}
    for c in CASES:
        with get(c, "prior") as p, np.load(PRIOR / (c + "-observed.npz")) as z:
            base = p["y"]
            t = p["t"]
            j = z["names"].tolist().index(EMM)
        info = rows[c] = {}
        for tag in (
            "partition",
            "instant",
            "memory",
            "group-partition",
            "group-memory",
            "group-instant",
        ):
            with get(c, tag) as p, get(c, tag + "bulk") as b:
                np.testing.assert_array_equal(p["t"], t)
                np.testing.assert_array_equal(b["t"], t)
                delta = p["y"] - b["y"]
                assert not np.delete(delta, j, axis=1).any()
                info[tag] = {
                    "maximum": float(abs(delta).max()),
                    "mean": float(abs(delta[:, j]).mean()),
                    "bulk_difference": float(abs(b["y"] - base).max()),
                }
                if "partition" in tag:
                    assert info[tag]["maximum"] < 1.0e-5
                    if tag.startswith("group-"):
                        assert info[tag]["bulk_difference"] < 1.0e-5
                elif tag.startswith("group-"):
                    y = base + delta
                    assert np.isfinite(y).all() and (y >= 0).all()
                    np.savez_compressed(
                        HERE / (c + "-" + tag.replace("group-", "bank-") + ".npz"),
                        y=y,
                        t=t,
                    )
    save("lane-control.json", rows)


if __name__ == "__main__":
    run()
