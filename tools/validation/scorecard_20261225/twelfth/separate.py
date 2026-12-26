"""Infer still-water offshore surge and resolve local setup at the same offshore stage."""

import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
import ocean
import shore
from scipy.ndimage import gaussian_filter1d


def run(event, mode, scale):
    flags = mode.split("-")
    trial = inlet.trial
    pack = ocean.pack
    wave = False
    stages = []

    def add(cfg, scale, scheme):
        data = pack(cfg, scale, scheme)
        if wave:
            data["waves"] = shore.conditions(event, cfg, flags)
        return data

    def dataset(*args):
        solve = inlet.solve
        desired = None

        def split(cfg):
            nonlocal wave, desired
            if desired is None:
                desired = np.array(cfg["sea"])
                return solve(cfg)

            # The first inverse correction used wave-free hydrodynamics.
            # Isolate setup by varying nothing except radiation stress.
            def monitor(z, r):
                assert (
                    r["closure"] < 1e-9
                    and r["lost"] == r["limited"] == 0
                    and r["maxTravel"] < 1
                )
                stages.append(
                    {
                        "sea": cfg["sea"][240:],
                        "levels": z[240:, [4, 0, 1]].tolist(),
                        "closure": r["closure"],
                        "hook_rmse": float(
                            np.mean((desired[240:] - z[240:, 4]) ** 2) ** 0.5
                        ),
                    }
                )

            monitor(*solve(cfg))
            wave = True
            z, r = solve(cfg)
            monitor(z, r)
            tau = inlet.travel(cfg)
            clock = 360 * np.arange(len(desired))
            # Re-estimate the offshore level with the Hook residual only.
            # Keep the same propagation delay and smoothing as the first solve.
            for i in range(2):
                residual = desired - z[:, 4]
                delta = gaussian_filter1d(residual, sigma=tau / 360)
                cfg["sea"] = (
                    np.array(cfg["sea"]) + np.interp(clock + tau, clock, delta)
                ).tolist()
                z, r = solve(cfg)
                monitor(z, r)
            r["iterations"] = stages
            return z, r

        with patch.object(inlet, "solve", split):
            trial(*args)

    assert "inverse" in flags
    with (
        patch.object(
            ocean, "HERE", Path(__file__).resolve().parent.parent / "eleventh"
        ),
        patch.object(ocean, "pack", add),
        patch.object(inlet, "trial", dataset),
    ):
        ocean.run(event, mode, scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
