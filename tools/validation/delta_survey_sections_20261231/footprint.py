"""Replay the original transport. Read only volumes within each verified section."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import time

import numpy as np

from sections import HERE, LEVELS, digest, read, require, write
from seal import CASES, checked, qd


def weights(count, fraction, width_fraction):
    """Cell lengths inside a width-sized window, clipped at the channel ends."""
    x = np.linspace(0., 1., int(count) + 1)
    if not 0. <= fraction <= 1. or not width_fraction > 0:
        raise ValueError("invalid sampling support")
    lo, hi = fraction - .5 * width_fraction, fraction + .5 * width_fraction
    overlap = np.maximum(0., np.minimum(x[1:], hi) - np.maximum(x[:-1], lo))
    return overlap * count


def supports(net, channels, sites, sections):
    rows = []
    for col, (site, j) in enumerate(zip(sites, channels, strict=True)):
        if site not in sections:
            continue
        spec = sections[site]
        n = int(net.n[j])
        for tag in LEVELS:
            span = spec["planes"][tag]
            if span["status"] != "accepted":
                continue
            z = spec["projected_fraction"]
            overlap = weights(n, z, span["span_m"] / spec["line_length_m"])
            select = np.flatnonzero(overlap > 0.)
            cell = min(int(z * n), n - 1)
            require(cell in select, "containing cell absent")
            rows.append((tag, col, net.first[j] + cell, select + net.first[j], overlap[select]))
    return rows


def diagnostic(water, grid, at, last, station):
    """Report one terminal's archived model flows. No operating states are inferred."""
    j = grid.channel_ids.index(station["id"])
    node = int(grid.net.up[j])
    require(station["connected"]["up"] == [station["id"]], "expected terminal station")
    q = water.flow[at + 1:last + 1, j, 0].astype(float)
    def stats(y):
        return dict(negative=int((y < 0).sum()), positive=int((y > 0).sum()), zero=int((y == 0).sum()),
                    mean_m3_s=float(y.mean()), min_m3_s=float(y.min()), max_m3_s=float(y.max()))
    ext = {grid.qext_names[h]: water.qext[at + 1:last + 1, h].astype(float)
           for h, idx in enumerate(grid.qext_at) if not grid.qext_pool[h] and idx == node}
    return dict(node=int(grid.node_ids[node]), channel_flux=stats(q),
                external={name: stats(series) for name, series in ext.items()},
                max_difference_m3_s=float(np.max(np.abs(q - sum(ext.values())))))


def simulate(archive, previous, sections, key):
    old = previous / (key + ".npz")
    record = read(previous / "sealed.json")["runs"][key]
    require(record["sha256"] == digest(old), "prior prediction digest")
    with np.load(old) as trace:
        sites, times = trace["sites"], trace["times"]
        channel, cell = trace["channel"], trace["cell"]
    with checked(archive, key, ".cache").open("rb") as f:
        water, source, grid, first, last, start, clock, given, held = pickle.load(f)[:9]
    np.testing.assert_array_equal(clock[first + 3:last + 1:3], times)
    channels = np.array([j for _, j, _ in given + held])
    require(all(s not in sections or grid.channel_ids[j] == sections[s]["id"]
                for s, j in zip(sites, channels, strict=True)), "named field identity")
    positions = supports(grid.net, channels, sites, sections)
    estimates = {arm: np.full_like(channel, np.nan) for arm in ("mapped_cell", *LEVELS)}
    done = np.zeros(len(times), dtype=bool)
    net = grid.net
    cols = np.asarray([p[1] for p in positions])
    ids = np.asarray([p[2] for p in positions])
    cells = np.concatenate([p[3] for p in positions])
    overlap = np.concatenate([p[4] for p in positions])
    starts = np.cumsum([0] + [len(p[3]) for p in positions[:-1]])
    levels = {tag: np.flatnonzero(np.array([p[0] for p in positions]) == tag) for tag in LEVELS}
    expected = np.array([net.first[j] + min(int(x * net.n[j] / net.length[j]), net.n[j] - 1)
                         for _, j, x in given + held])

    def observe(r, block, *_):
        if (r - first) % 3:
            return
        k = (r - first) // 3 - 1
        require(0 <= k < len(times) and times[k] == clock[r] and not done[k], "step")
        mass = np.bincount(net.channel_of, block.c * block.v)
        volume = np.bincount(net.channel_of, block.v)
        require(np.array_equal(mass[channels] / volume[channels], channel[k]), "changed channel")
        require(np.array_equal(block.c[expected], cell[k]), "changed cell")
        v = block.v[cells] * overlap
        total = np.add.reduceat(v, starts)
        require((total > 0).all(), "dry footprint")
        means = np.add.reduceat(block.c[cells] * v, starts) / total
        require(np.all(means >= np.minimum.reduceat(block.c[cells], starts) - 1e-8), "lower bound")
        require(np.all(means <= np.maximum.reduceat(block.c[cells], starts) + 1e-8), "upper bound")
        estimates["mapped_cell"][k, cols] = block.c[ids]
        for tag, ix in levels.items():
            estimates[tag][k, cols[ix]] = means[ix]
        done[k] = True

    _, _, _, balance = qd.run(water, source, grid, first, last, [], start=start,
                              every=last + 1, tally=observe)
    residual = abs(balance["unaccounted"]) / max(abs(balance["mass_start"]) + abs(balance["in"]), 1.)
    require(done.all() and residual < 1e-7 and residual == record["relative_inventory_residual"], "inventory")
    terminal = diagnostic(water, grid, first, last, sections["TPP"])
    return dict(**estimates, times=times, sites=sites), dict(prior=record["sha256"], terminal=terminal,
                                                           inventory=float(residual))


def solve(archive, previous, survey, output):
    output.mkdir(exist_ok=False)
    sections = read(survey)["cross_sections"]
    cases = {}
    for key in CASES:
        values, result = simulate(archive, previous, sections, key)
        f = output / (key + ".npz")
        np.savez_compressed(f, **values)
        cases[key] = dict(**result, sha256=digest(f))
        print(key, cases[key]["inventory"], flush=True)
    dependencies = {p.name: digest(p) for p in (Path(__file__), HERE / "sections.py",
                                                HERE / "scores.py", survey, previous / "sealed.json")}
    write(output / "section-lock.json", dict(cases=cases, dependencies=dependencies, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "previous", "survey", "output"):
        p.add_argument(key, type=Path)
    solve(**vars(p.parse_args()))
