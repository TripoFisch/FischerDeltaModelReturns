"""Historical inverse with directional radiation stress in both passes."""

import sys
from pathlib import Path
from unittest.mock import patch

import ocean

import spectra


def run(event, mode, scale):
    old = ocean.pack

    def pack(cfg, scale, scheme):
        return dict(old(cfg, scale, scheme), waves=spectra.setup(event, cfg))

    with (
        patch.object(ocean, "pack", pack),
        patch.object(ocean, "HERE", Path(__file__).resolve().parent),
    ):
        ocean.run(event, mode, scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
