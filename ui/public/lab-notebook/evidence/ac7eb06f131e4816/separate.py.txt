"""A channel-agnostic, finite-bed post-issue intervention on trusted replays."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import replay

INDEX = 90
MODES = tuple(f"release{i}" for i in range(7)) + ("both", "up_only", "down_only")
RELEASE = replay.release


def areas(g, index):
    home = g.channel_ids.index(index)
    a, b = np.asarray(g.net.up), np.asarray(g.net.down)
    core = np.arange(len(a)) == home
    if a[home] == b[home]:
        raise ValueError("One-node reach")
    up = ((a == a[home]) | (b == a[home])) & ~core
    down = ((a == b[home]) | (b == b[home])) & ~core
    if (up & down).any():
        raise ValueError("Parallel path shares both ports")
    names = np.asarray(g.channel_ids, dtype=object)
    ports = {
        name: {"node": int(g.node_ids[node]), "arms": names[mask].tolist()}
        for name, mask, node in (("up", up, a[home]), ("down", down, b[home]))
    }
    ports["length_m"] = float(g.net.length[home])
    ports["cells"] = int(g.net.n[home])
    return home, ports, (core, up, down, ~(core | up | down))


def allowed(mode, masks):
    home, up, down, far = masks
    if mode not in MODES:
        raise ValueError(mode)
    if mode == "up_only":
        return ~down
    if mode == "down_only":
        return ~up
    i = MODES.index(mode)
    return (home & bool(i & 1)) | ((up | down) & bool(i & 2)) | (far & bool(i & 4))


class Division(replay.Intervention):
    """Disable finite releases only. Do not alter deposition or issue state."""

    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.home, self.ports, masks = areas(g, INDEX)
        self.local = masks[0][g.net.channel_of]
        self.enable = allowed(mode, masks)[g.net.channel_of]
        self.supply = np.zeros((len(clock), 5))

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        release, _ = RELEASE("both", stock, shear, limit, tau, depth, dt, local)
        if self.mode == "both":
            requested = limit * np.maximum(shear / tau - 1.0, 0.0)
            self.supply[self.record, :3] = [
                requested[local].sum(),
                release[local].sum(),
                np.any(local & (requested > stock)),
            ]
        release[~self.enable] = 0.0
        return release, None

    def step(self, record, tr, geo, flow, dt):
        self.record = record
        if self.mode == "both":
            self.supply[record, 3:] = flow[self.home]
        return super().step(record, tr, geo, flow, dt)


def run(water, out, d):
    if d not in replay.DATES:
        raise ValueError("Unregistered date")

    def experiment(*args):
        trial = Division(*args)
        instances[trial.mode] = trial
        return trial

    def release(*args):
        trial = instances[args[0]]
        return trial.release(*args)

    instances = {}
    with patch.multiple(replay, Intervention=experiment, release=release, MODES=MODES):
        replay.replay(water, out, d, MODES)
    x = instances["both"]
    idx = x.clock > x.issue
    np.testing.assert_array_equal(x.supply[idx, 1], x.trace[idx, 0])
    np.testing.assert_allclose(
        (x.trace[idx, 1] - x.trace[idx, 0]).cumsum() + x.initial["local_kg"],
        x.trace[idx, 2],
        rtol=1e-10,
        atol=1e-6,
    )
    np.savez(out / (d + "-capacity.npz"), info=x.supply[idx], clock=x.clock[idx])
    (out / (d + "-arms.json")).write_text(
        json.dumps(x.ports, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
