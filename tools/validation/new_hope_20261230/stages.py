"""Capacity, closed-bank control, overtopping and drainage on the actual terrain.

Vertical datum is NAVD88. All boundary levels below are controlled tests.
"""
import hashlib
import json
from pathlib import Path

import numpy as np

from fdmr_plugins import flooded, tidal_network
from fdmr_plugins.flooded import ground

REGION = Path("regions/sf-bay-delta")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def experiment(name, b, mode, save=None):
    # Prescribe each bank node identically. The idealised connector channels
    # only provide boundary nodes. The tested face fluxes are the real 2D block's.
    nodes = sorted(set(n for n, *_ in b.breaches))
    low = min(v for _, _, z in b.breaches for v in z)
    baseline = low - .4
    initial = low + .3 if mode == "drain" else baseline
    steps = 240
    dt = 300.
    peak = low - .05 if mode == "closed" else low + .5
    levels = np.interp(np.arange(1, steps+1), [0, 12, 36, 96, 120, steps],
                       [initial, initial, peak, peak, baseline, baseline] if mode != "drain"
                       else [initial, initial, initial, baseline, baseline, baseline])
    sec = ([-10., 20.], [60., 60.], [60., 120.])
    channels = [(k, k+1, 2000., .03, [sec]*5) for k in range(len(nodes)-1)]
    net = tidal_network.Network(len(nodes), channels, [], [], nodes, list(range(len(channels))), [], [])
    run = tidal_network.Run(0, dt, steps, .6, [(i, levels.tolist()) for i in range(len(nodes))], [], [],
                            ([initial]*len(nodes), [([initial]*5, [0.]*5) for _ in channels], []))
    tidal_network.add_ground(net, run, b, name)
    _, _, _, pts = tidal_network.simulate(net, run, points=True)
    water = pts.blocks[0]
    lay = flooded.layout(net.flooded[0])
    if save is not None:
        np.save(save, water.volume)
    held = water.volume.sum(axis=1)
    wet = np.sum(water.volume > .01*b.dx**2, axis=1)
    flux = water.passed[:, lay.faces:] * lay.bank_sign
    received = float(np.maximum(0, flux).sum())
    drained = float(-np.minimum(0, flux).sum())
    unaccounted = held[-1] - held[0] - received + drained
    scale = max(1., received + drained)
    delta = np.diff(held)-flux.sum(axis=1)[1:]
    return dict(forcing=mode, stage_min_m=float(min(levels)), stage_max_m=float(max(levels)),
                crest_min_m=low, cells=int(len(lay.cells)), banks=len(lay.bank_sign),
                duration_h=steps*dt/3600, received_m3=received, drained_m3=drained,
                initial_m3=float(held[0]), maximum_m3=float(held.max()), final_m3=float(held[-1]),
                minimum_cell_m3=float(water.volume.min()), maximum_wet_cells=int(wet.max()),
                final_wet_cells=int(wet[-1]), maximum_interval_error_m3=float(np.max(np.abs(delta))),
                residual_m3=float(unaccounted), relative_residual=float(abs(unaccounted)/scale))


if __name__ == "__main__":
    output = {}
    for name, block in ground.load(REGION):
        print(name, flush=True)
        out = dict(terrain_sha256=digest(REGION / "ground" / f"{name}.json"))
        for mode in ("closed", "overtop", "drain"):
            out[mode] = experiment(name, block, mode)
            print(mode, out[mode], flush=True)
        output[name] = out
    Path(__file__).with_name("stages.json").write_text(json.dumps(output, indent=2, allow_nan=False)+"\n")
