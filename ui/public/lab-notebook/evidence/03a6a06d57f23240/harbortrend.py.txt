"""Transfer measured-site slow temperature forecasts on matched archived clocks."""

import os
from pathlib import Path

import numpy as np
from density import SITES
from paired import baseline
from thermfront import THERMAL, centre, digest, get, run

METHODS = ("routine", "split", "whole")


def departures(signals):
    z = np.array([centre(x) for x in signals])
    return np.median(z - z[:, :1], axis=0)


def prepare(db, d, cols, times, values, meta):
    root = Path(os.environ["X"])
    _, a, record = baseline(d, root)
    n = len(times)
    assert tuple(a["sites"]) == SITES
    np.testing.assert_array_equal(a["times"][:n], times)
    peers = {}
    cutoff = record["issue"]
    for i, s in enumerate(SITES):
        j = cols["names"].index(s)
        np.testing.assert_array_equal(values[:, j], a["base"][:n, i])
        pts, _ = get(db, s, THERMAL, cutoff - 4 * 3600, cutoff)
        if pts:
            assert max(pts) <= cutoff
            peers[meta[s]["channel"]] = a["pair"][:n, i]
    log = {
        "digest": digest(root / "heatevents" / "combined" / (d + ".npz")),
        "eligible": sorted(peers),
    }

    def apply(site, pred, details):
        code = meta[site]["channel"]
        donors = [x for ch, x in peers.items() if ch != code]
        assert len(donors) >= 3
        averaged = departures(donors)
        local = pred["channel"]
        slow = centre(local)
        fast = local - slow
        origin = pred["hold"][0]
        pred["routine"] = origin + (fast - fast[0]) + averaged
        pred["split"] = (pred["routine"] + pred["local"]) / 2.0
        pred["whole"] = origin + np.median(
            np.array(donors) - np.array(donors)[:, :1], axis=0
        )
        details["routine_peers"] = [k for k in sorted(peers) if k != code]
        for k in METHODS:
            z = pred[k]
            assert np.isfinite(z).all() and -2 <= z.min() <= z.max() <= 45

    return apply, log


if __name__ == "__main__":
    run("harbortrend", prepare)
