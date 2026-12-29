"""The previous ownership.json was frozen by map.sha256, not ownership.sha256."""

from contextlib import chdir
from importlib import import_module
from unittest.mock import patch

import mouth_grid as mg


def run():
    mg.freeze("map_alias")
    with chdir(mg.OLD), patch.dict(mg.os.environ, {"ST": str(mg.ARCHIVE)}):
        donor = import_module("read_gate_plot")
    verify = donor.lock

    def alias(name):
        return verify("map" if name == "ownership" else name)

    with patch.object(donor, "lock", alias):
        mg.main()


if __name__ == "__main__":
    run()
