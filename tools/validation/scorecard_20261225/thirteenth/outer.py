"""Retain a transect across the bay outside the inlet from each inverse replay."""

import sys
from unittest.mock import patch

import direction
import inlet
import numpy as np
from support import save


def run(event, scale):
    mode = (
        "fixed-wide-"
        + ("audit-inverse-field-turn-pressure" if event == "sandy" else "inverse-turn")
        + "-advect-direction"
    )
    trial = inlet.trial

    def sample(*args):
        solver = inlet.solve
        seen = set()

        def capture(cfg):
            _, loc = inlet.domain(scale, "banks")
            j, i = divmod(cfg["probes"][0], cfg["nx"])
            y = loc[0][1] + (np.arange(cfg["ny"]) - j) * cfg["dy"] / 111195
            x = loc[0][0] + (np.arange(cfg["nx"]) - i) * cfg["dx"] / 111195 / np.cos(
                np.radians(40.54)
            )
            iy = int(abs(y - 40.464).argmin())
            ix = np.flatnonzero(abs(x + 74.1475) < 0.027)
            idx = iy * cfg["nx"] + ix
            assert (
                np.all(np.array(cfg["active"])[idx])
                and np.min(np.array(cfg["depth"])[idx]) > 0.0
            )
            n = len(cfg["probes"])
            z, r = solver(dict(cfg, probes=cfg["probes"] + idx.tolist()))
            if "uncorrected" in seen:
                save(
                    f"section_{event}_{scale}",
                    {
                        "y": y[iy],
                        "x": x[ix].tolist(),
                        "tx": cfg["tx"],
                        "ty": cfg["ty"],
                        "z": z[:, n:].tolist(),
                        "coarse": z[:, :4].tolist(),
                    },
                )
            seen.add("uncorrected")
            return z[:, :n], r

        with patch.object(inlet, "solve", capture):
            trial(*args)

    with patch.object(inlet, "trial", sample):
        direction.run(event, mode, scale)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
