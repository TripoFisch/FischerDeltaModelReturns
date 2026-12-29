"""Make private replays with original water and a receipt for the warm transfer."""

import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import additional
import make_fields
from fdmr_plugins.dsm2 import shadow_transport as shadow
from warm import driver


def prepare(package, case):
    original = shadow.transfer

    def capture(base, warm, grid, water, joins):
        out, receipt = original(base, warm, grid, water, joins)
        with Path("bridge.cache").open("xb") as fp:
            pickle.dump((base, joins, driver.state_digest(out)), fp, protocol=5)
        return out, receipt

    with patch.object(shadow, "transfer", capture):
        if case in additional.WINDOWS:
            additional.HERE = Path.cwd()
            additional.prepare(package, case)
        else:
            make_fields.prepare(package, case)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2])
