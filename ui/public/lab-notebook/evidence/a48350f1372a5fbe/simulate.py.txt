"""Replay one layer, pinning the locally created hydraulic cache before use."""
from pathlib import Path
import hashlib
import json
import pickle
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta


def audit_initial_interval(g, water, geometry, inputs):
    """Reproduce the rejected start and isolate each step without changing the acceptance gate."""
    source, initial, surface = inputs
    states = []

    def measure(i, tr, flow, *_):
        surface.step(i, tr, geometry, flow, g.dt)
        states.append(tr.mass() - tr.inn + tr.out - surface.transferred)

    *_, check = oq.qd.run(water, source, g, 0, water.records - 1, [], initial,
                          every=water.records, concentration_unit=oq.LAYERS["temperature"][1], tally=measure)
    residuals = np.diff([check["mass_start"], *states])
    print(json.dumps(dict(first_interval=float(residuals[0]), largest_later=float(np.max(abs(residuals[1:]))),
                          full_residual=float(np.sum(residuals)), check=check, exchange=surface.transferred),
                     indent=2))


def main(folder, expected, field, mode="solved"):
    start = time.monotonic()
    path = folder / "network.pickle"
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("private hydraulic cache changed")
        stream.seek(0)
        g, water, channels, z = pickle.load(stream)
    data = json.loads((folder / oq.INPUT).read_bytes())
    cfg = delta.load(Path("regions/sf-bay-delta"))
    clock = oq.clock_of(g, water)
    times = clock[(clock % oq.STEP == 0) | (clock == clock[0])]
    geometry = oq.surface_exchange.sections(channels, z, water)
    inputs = oq.forcing(data, cfg, field, g, clock)
    if mode == "trace" and field == "temperature":
        return audit_initial_interval(g, water, geometry, inputs)
    if mode not in ("raw", "solved"):
        raise ValueError("select raw, solved or trace (temperature only)")
    layer, budget = oq.carry(field, g, water, times, geometry, inputs, first=int(mode == "solved"))
    future = layer.channels[times > data["issue"]]
    summary = dict(quantity=field, unit=layer.unit, channels=len(channels), pools=g.net.pools,
                   started=int(clock[0]), issue=data["issue"], ended=int(clock[-1]), step=g.dt,
                   published=len(times), after_issue=len(future), budget=budget,
                   minimum=float(future.min()), maximum=float(future.max()),
                   percentiles=np.percentile(future, [1, 50, 99]).tolist(),
                   varying_channels=int(np.count_nonzero(np.ptp(future, axis=0))),
                   digest=hashlib.sha256(layer.channels.astype("<f4").tobytes()).hexdigest())
    print(json.dumps(summary, indent=2, allow_nan=False))
    if mode == "raw":
        return
    np.savez(folder / (field + ".npz"), times=times, channels=layer.channels, pools=layer.pools)
    print("Seconds", time.monotonic() - start, file=sys.stderr)


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
