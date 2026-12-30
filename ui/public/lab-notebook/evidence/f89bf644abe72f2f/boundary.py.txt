"""Isolated terrain sensitivity. A prescribed external stage is never a forecast."""
import csv
import datetime as dt
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from fdmr_plugins import flooded, tidal_network
from fdmr_plugins.flooded import ground, KX, KY

REGION = Path('regions/sf-bay-delta')
SITE = (-121.42178409350697, 38.23858011965803)


def dist(p):
    return float(np.hypot((p[0] - SITE[0]) * KX, (p[1] - SITE[1]) * KY))


def profile(path):
    midnight = dt.datetime(1986, 2, 20)
    hours, values = [], []
    with path.open() as stream:
        for row in csv.DictReader(stream):
            assert row['STATION_ID'] == 'BEN' and row['UNITS'] == 'FEET'
            day = dt.datetime.strptime(row['DATE TIME'], '%Y%m%d %H%M')
            if day < midnight or row['VALUE'] == '---' or row['DATA_FLAG'].strip():
                continue
            h = (day - midnight).total_seconds() / 3600.
            if hours and h - hours[-1] > 6:
                break
            hours.append(h)
            values.append((float(row['VALUE']) - .75) * .3048)
    assert hours[0] == 0 and all(np.diff(hours) > 0)
    return np.interp(np.arange(int(hours[-1] * 12 + 1)) / 12, hours, values), len(hours)


def exposed(block):
    for c in np.flatnonzero(np.isfinite(block.bed)):
        i, j = c % block.nx, c // block.nx
        for side, (dx, dy) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            a, b = i + dx, j + dy
            if (0 <= a < block.nx and 0 <= b < block.ny and
                    np.isfinite(block.bed[b * block.nx + a])):
                continue
            x, y = block.where(c)
            p = (x + dx * block.dx / (2 * KX), y + dy * block.dx / (2 * KY))
            yield (dist(p), (int(c), side), p)


def choices(block):
    d, k, j, p = min((dist(p), k, j, p) for k, j, p in ground.face_points(block))
    node, faces, levels = block.breaches[k]
    near = faces[j]
    d1, east, pe = min(exposed(block))
    assert near != east
    return {
        'intact': (d, near, p, levels[j], 0),
        'nearest_link': (d, near, p, block.bed[near[0]], 0),
        'east_limit': (d1, east, pe, block.bed[east[0]], 0),
        'east_noon': (d1, east, pe, block.bed[east[0]], 12),
    }


def simulate(block, stage, choice):
    distance, face, xy, sill, lag = choice
    levels = stage[12 * lag:]
    # One tested interface to a stage reservoir. Both channel ends are
    # prescribed. All other tract edges are sealed for this local test.
    selected = replace(block, breaches=[(0, [face], [sill])])
    sec = ([-10., 20.], [60., 60.], [60., 120.])
    channels = [(0, 1, 2000., .03, [sec] * 5)]
    network = tidal_network.Network(2, channels, [], [], [0, 1], [0], [], [])
    start = float(levels[0])
    run = tidal_network.Run(0, 300., len(levels) - 1, .6, [(i, levels[1:].tolist()) for i in [0, 1]],
                            [], [], ([start, start], [([start] * 5, [0.] * 5)], []))
    tidal_network.add_ground(network, run, selected, 'new_hope')
    # Do not let a lowered opening create an artificial lake at startup.
    run.initial[2][-1] = [min(-10., float(np.nanmin(selected.bed)) - 1.)]
    _, _, _, points = tidal_network.simulate(network, run, points=True)
    water = points.blocks[0]
    layout = flooded.layout(network.flooded[0])
    flow = (water.passed[:, layout.faces:] * layout.bank_sign).sum(axis=1)
    stored = water.volume.sum(axis=1)
    wet = (water.volume > .01 * block.dx**2).sum(axis=1)
    incoming, returned = np.maximum(flow, 0).sum(), -np.minimum(flow, 0).sum()
    residual = (stored[-1] - stored[0] - incoming + returned)
    rel = float(abs(residual) / max(incoming + returned, 1.))
    assert water.volume.min() >= 0. and stored[0] == 0. and rel < 1.e-6
    return dict(distance_m=distance, face=face, longitude_latitude=xy, bottom_m=block.bed[face[0]],
                sill_m=sill, start_hour=lag, end_hour=lag + (len(levels) - 1) / 12,
                stage_m=[levels.min(), levels.max()], initial_m3=stored[0], final_m3=stored[-1],
                max_m3=stored.max(), max_wet=int(wet.max()), final_wet=int(wet[-1]),
                inflow_m3=incoming, outflow_m3=returned, residual_m3=residual, relative=rel,
                max_interval_error_m3=float(np.max(abs(np.diff(stored) - flow[1:]))),
                hourly=[(lag + k//12, float(stored[k]), int(wet[k])) for k in range(0, len(stored), 12)])


def run(path, out):
    block = dict(ground.load(REGION))['new_hope']
    levels, valid = profile(path)
    report = dict(ben_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  terrain_sha256=hashlib.sha256((REGION / 'ground/new_hope.json').read_bytes()).hexdigest(),
                  valid_hourly=valid, dx=block.dx, runs={})
    for name, choice in choices(block).items():
        print(name, choice, flush=True)
        result = report['runs'][name] = simulate(block, levels, choice)
        print(name, result['max_wet'], result['final_m3'], result['relative'], flush=True)
        out.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
