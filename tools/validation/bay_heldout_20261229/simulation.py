"""Exercise both APIs and an absent station on synthetic inputs, no gauge access."""

from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import delivery
import protocol


def main():
    clock = protocol.DATA
    t = np.arange(clock.stamp("2001-01-01"), clock.stamp("2001-01-17") + 1, 600)
    unit = np.sin(2 * np.pi * (t - t[0]) / 3600.0 / 12.4206)
    streams = {}
    for i, site in enumerate([clock.BOUT, *clock.TARGETS]):
        y = np.roll(unit, i * 4)
        q = np.ones(len(t), bool)
        q[320 + i :: 120] = False
        use = np.ones(len(t), bool)
        use[846 + i] = False
        streams[site] = t[use], y[use], q[use]
    with (
        TemporaryDirectory(dir=protocol.STORE) as folder,
        chdir(folder),
        patch.object(protocol.MODULES["trials"], "ROOT", Path(folder)),
        patch.dict(
            clock.CALENDAR,
            {
                "mock": ("2001-01-01", "2001-01-03", "2001-01-17"),
                "empty": ("2001-01-01", "2001-01-03", "2001-01-17"),
            },
        ),
    ):
        test = delivery.replay("mock", streams, (300, 150), False)
        assert all(row["complete"] for row in test["families"].values())
        for dt in (300, 150):
            for method in delivery.MAIN:
                assert len(test["steps"][str(dt)][method]["omissions"]) == 26
            report = protocol.read(f"stages-mock-{dt}.json")
            for item in report.values():
                for site in clock.TARGETS:
                    assert item["stations"][site]["paired"]["n"] == 2015
                    assert item["stations"][site]["both_00"]["n"] < 2015
        del streams[clock.TARGETS[-1]]
        blocked = delivery.replay("empty", streams, (300,), False)
        assert "failure" in blocked and not blocked["steps"]
        # Check the surviving support without solving another synthetic tide.
        hold = delivery.site_support(streams, t[288], t[-1])
        assert sum(r["usable"] for r in hold.values()) == 2
    print("Both synthetic paths, gaps, flags and strict support stop verified.")


if __name__ == "__main__":
    main()
