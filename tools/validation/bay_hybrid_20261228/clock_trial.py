"""Paired tests of externally fixed rules and internal integration intervals."""

from pathlib import Path
import os
import sys
from unittest.mock import patch
import numpy as np
import layout_review as layout
from breach import HERE
import fdmr_py

FAMILIES = {"logged": 300, "half": 150, "quarter": 75}


class Trace(layout.Steps):
    def __init__(self, sv):
        super().__init__(sv)
        self.log = []

    def step(self, params, inflow):
        # Native retries go to stderr. Restore the fd before the next rule.
        with open("clock-last.log", "w+b") as stream:
            fd = os.dup(2)
            try:
                os.dup2(stream.fileno(), 2)
                n = super().step(params, inflow)
            finally:
                os.dup2(fd, 2)
                os.close(fd)
            stream.seek(0)
            trace = stream.read().decode().splitlines()
        if trace:
            self.log.append([len(self.records) - 1, trace])
        return n


def run(pkg, c, name):
    assert (
        Path(fdmr_py.__file__).resolve().parent
        == Path(os.environ["RESEARCH"]) / "build/clock"
    )
    base = name.removesuffix("shut")
    os.environ["DELTA_RESEARCH_STEP"] = str(FAMILIES[base])
    with patch.object(layout, "Steps", Trace):
        layout.trial(pkg, c, name, base=base, tol=1e-4, collect=True)
    if base == "logged":
        import json

        def read(key):
            return json.loads((HERE / (c + "-" + key + ".json")).read_text())

        metric = read(name + "-error")["original"]
        if name == base:
            assert max(v["relative"] for v in metric.values()) <= 1e-5, metric
        else:
            other = read("closed-identity")
            for a, b in [("y", "salt"), ("flow", "flow"), ("volume", "volume")]:
                np.testing.assert_allclose(
                    metric[a]["relative"], other[b], rtol=0.02, atol=1e-8
                )
            np.testing.assert_allclose(
                metric["y"]["max"], other["peak"], rtol=1e-6, atol=1e-5
            )


if __name__ == "__main__":
    for group in sys.argv[3:]:
        for tag in (group, group + "shut"):
            run(Path(sys.argv[1]), sys.argv[2], tag)
