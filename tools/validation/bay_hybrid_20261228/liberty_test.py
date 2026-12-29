"""Fixed-layout research comparisons with the minimum-residual one-way law."""

from pathlib import Path
import os
import sys
from unittest.mock import patch
import fdmr_py
import numpy as np
import layout_review as layout
from valve_trial import Endpoints
from solver_checks import read, HERE

PORT = {
    "splitcheck": "null",
    "easttest": "eastfixed",
    "northtest": "northfixed",
    "bothtest": "bothfixed",
}
BASE = "valveminimum"
SHUT = BASE + "shut"


def control(c):
    test = read(HERE / (c + "-" + SHUT + "-error.json"))
    assert max(row["relative"] for row in test["paired"].values()) <= 1e-5
    assert test["first_split"] is None and test["first_settings"] is None
    for arm in (BASE, SHUT):
        rule = read(HERE / (c + "-" + arm + "-law.json"))
        assert rule["negative"] == 0 and rule["bad"] == 0
        assert rule["count"] > 0
    for a, b in zip((BASE, SHUT), ("logged", "loggedshut"), strict=True):

        def count(t):
            return len(read(HERE / (c + "-" + t + "-why.json"))["events"][0])

        assert count(a) <= count(b)
    h = Path.cwd() / ("pair" + BASE)
    with np.load(HERE / (c + "-" + BASE + ".npz")) as z:
        np.testing.assert_array_equal(z["y"], np.load(h / "y.npy"))


def run(pkg, c, name):
    assert (
        Path(fdmr_py.__file__).resolve().parent
        == Path(os.environ["RESEARCH"]) / "build/valve"
    )
    control(c)
    os.environ["DELTA_RESEARCH_VALVE"] = "minimum"
    with patch.object(layout, "Steps", Endpoints):
        layout.trial(
            pkg, c, name, base=BASE, tol=1.0e-4, collect=True, opening=PORT[name]
        )


if __name__ == "__main__":
    for a in sys.argv[3:]:
        run(Path(sys.argv[1]), sys.argv[2], a)
