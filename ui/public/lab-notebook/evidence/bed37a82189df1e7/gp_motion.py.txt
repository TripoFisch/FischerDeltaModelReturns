"""Hold field water properties fixed when measuring path-length effects."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from ax_sources import positive
from ax_time import prior, speed

from gp_sources import LABELS, read, save, station
from gp_target import at, track


def dist(site, path, s):
    labels, pts = track(site)
    x = np.vstack([at(site, path, s), pts[path][labels > s]])
    return np.linalg.norm(np.diff(x, axis=0), axis=1).sum()


def stats(times, rows, rng):
    grouped = defaultdict(list)
    for i, r in enumerate(rows):
        grouped[r.visit].append(i)
    sections = list(grouped.values())
    if len(sections) == len(times):
        t = times[rng.integers(0, len(times), size=(4000, len(times)))]
        distribution = np.median(t, axis=1)
    else:
        ids = rng.integers(0, len(sections), size=(4000, len(sections)))
        distribution = [
            np.median(times[np.concatenate([sections[ix] for ix in sample])])
            for sample in ids
        ]
    return {
        "n": len(times),
        "visits": len(sections),
        "median": np.median(times),
        "p90abs": np.quantile(abs(times), 0.9),
        "over_step": int(np.sum(abs(times) > 900.0)),
        "visit_interval": np.quantile(distribution, [0.025, 0.975]),
    }


def run():
    from gp_lock import complete

    complete()
    table = {}
    rng = np.random.default_rng(281230)
    topology = read("topology")
    for name, key in LABELS.items():
        row = station(name)
        train, model = prior(key)
        base = row["registered_m"]
        full = (
            topology[name]["center"]["length_m"] - topology[name]["prior"]["length_m"]
        )
        local = dist(name, "center", base) - dist(name, "prior", base)
        note = {"station": key, "entire_m": full, "remaining_m": local, "years": {}}
        table[name] = note
        for y in (2023, 2024):
            obs = positive(key, y)
            if not obs or model is None:
                continue
            assert max(v.t for v in train) < min(v.t for v in obs)
            vel = speed(model, obs)
            estimates = {}
            for method, d in (("entire", full), ("remaining", local)):
                estimates[method] = {
                    mode: stats(d / u, obs, rng) for mode, u in vel.items()
                }
            note["years"][y] = {
                "median_section_m": np.median([v.m.width for v in obs]),
                "displacement_ratio": topology[name]["center"]["largest_displacement_m"]
                / np.median([v.m.width for v in obs]),
                **estimates,
            }
    save("travel", table)


if __name__ == "__main__":
    run()
