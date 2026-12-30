"""Replay unchanged and new temperatures while sampling additional channels.

Capture only. Temperatures from the verification period are never read here.
"""

import json
import multiprocessing as mp
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pondflux
from memory import SITES, digest, oq
from origin import KEYS, cross


def sample(job):
    day, variant = job
    u = Path(os.environ["U"])
    out = u / "expanded" / variant
    work = Path(os.environ["W"])
    root = Path(os.environ["X"])
    db = Path(os.environ["REF"])
    initialize = cross.inputs
    prior = np.load(
        u
        / variant
        / ("pondflux" if variant == "pondflux" else "unchanged")
        / (day + "-C.npz")
    )
    rows = []
    log = {}

    def configure(case, packet, name):
        src, start, air = initialize(case, packet, name)
        _, water, cfg, _, g, w, geo, clock = case
        issue = packet["issue"]
        at = np.searchsorted(clock, issue)
        if variant == "pondflux":
            air, _ = pondflux.prepare(air, cfg, g, w, geo, clock, at, "pondflux")
        else:
            assert variant == "control"
        lines = {
            r["site"]: r
            for r in cfg["assimilation"]["stations"]
            if r["source"] == "cdec"
        }
        assert len(lines) == len(set(lines))
        order = list(lines)
        indexes = np.array([g.channel_ids.index(lines[s]["channel"]) for s in order])
        distances = np.array([lines[s]["distance"] * 0.3048 for s in order])
        archive = np.flatnonzero((clock > issue) & (clock % 900 == 0))
        np.testing.assert_array_equal(clock[archive], prior["times"])
        assert lines["LIB"]["channel"] == 404
        point, missing = oq.sensors(g, [lines["LIB"]], clock[archive], np.nan)
        assert not missing and len(point) == 1
        spot = point[0]
        pool = g.pool_names.index("liberty")
        log.update(
            {
                "names": order,
                "channel_ids": [lines[s]["channel"] for s in order],
                "length_m": g.net.length[indexes].tolist(),
                "position_m": distances.tolist(),
                "water": water,
                "issue": int(issue),
                "legacy_columns": [
                    g.channel_ids.index(
                        next(a["channel"] for a in cfg["temp_checks"] if a["site"] == s)
                    )
                    for s in SITES
                ],
            }
        )
        old_step = air.step

        def monitor(i, tr, sections, flow, dt):
            old_step(i, tr, sections, flow, dt)
            if clock[i] <= issue or clock[i] % 900:
                return
            assert i == archive[len(rows)]
            mean = np.bincount(g.net.channel_of, tr.v * tr.c) / np.bincount(
                g.net.channel_of, tr.v
            )
            np.testing.assert_array_equal(
                mean[log["legacy_columns"]].astype(np.float32),
                prior["future"][len(rows)],
            )
            cell = tr.c[spot.left] + spot.weight * (tr.c[spot.right] - tr.c[spot.left])
            rows.append(np.r_[mean[indexes].astype(np.float32), cell, tr.cp[pool]])

        air.step = monitor
        return src, start, air

    with patch.object(cross, "inputs", configure):
        cross.run((day, ("C",), work, root, db, out))
    assert len(rows) == len(prior["times"])
    matrix = np.array(rows)
    assert (
        np.isfinite(matrix).all() and -2.0 <= np.min(matrix) <= np.max(matrix) <= 45.0
    )
    out_data = out / (day + "-extended.npz")
    np.savez(out_data, temperatures=matrix, times=prior["times"])
    reference = (
        u
        / variant
        / ("pondflux" if variant == "pondflux" else "unchanged")
        / (day + "-C.npz")
    )
    assert digest(reference) == digest(out / (day + "-C.npz"))
    log.update({"original": digest(reference), "extended": digest(out_data)})
    (out / (day + "-capture.json")).write_text(json.dumps(log, allow_nan=False) + "\n")
    print(day, variant, "complete", flush=True)


if __name__ == "__main__":
    queue = []
    for name in ("control", "pondflux"):
        (Path(os.environ["U"]) / "expanded" / name).mkdir(exist_ok=True, parents=True)
        queue.extend((d, name) for d in KEYS)
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(sample, queue, chunksize=1))
