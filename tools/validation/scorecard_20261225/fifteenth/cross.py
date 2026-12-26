"""Track cross-bay stages and the previously closed flanks of the nest."""

import sys
from unittest.mock import patch

import inlet
import numpy as np
import ocean
import outer
import parent
from gates import read
from support import save


def run(event, scale):
    controls = read(f"section_{event}_{scale}")
    incident = read(f"incident_{event}_{scale}")
    samples = incident["cells"]
    trial = inlet.trial

    def extract(*args):
        solve = inlet.solve
        phase = []

        def sample(cfg):
            n = len(cfg["probes"])
            if not phase:
                phase.append(1)
                return solve(cfg)
            # Same model faces and forcing, additional outputs only.
            idx = [k for k in samples if cfg["active"][k] and cfg["depth"][k] > 0.0]
            z, r = solve(dict(cfg, probes=cfg["probes"] + idx))
            assert np.array_equal(z[:, :4], controls["coarse"])
            save(
                f"flanks_{event}_{scale}",
                {
                    "wet": [samples.index(k) for k in idx],
                    "propagation": z[:, :9].tolist(),
                    "edge": z[:, n:].tolist(),
                },
            )
            return z[:, :n], r

        with patch.object(inlet, "solve", sample):
            trial(*args)

    def rerun(*args):
        with (
            patch.object(inlet, "trial", extract),
            patch.object(ocean, "HERE", parent.HERE),
            patch.object(ocean, "save", lambda k, r: None),
        ):
            # Restore the parent directional spectrum on both passes.
            original = ocean.pack

            def pack(cfg, scale, scheme):
                return dict(original(cfg, scale, scheme), waves=incident["waves"])

            with patch.object(ocean, "pack", pack):
                ocean.run(*args)

    with (
        patch.object(outer.direction, "run", rerun),
        patch.object(outer, "save", lambda k, r: None),
    ):
        outer.run(event, scale)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
