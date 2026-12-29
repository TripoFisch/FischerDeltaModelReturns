"""Internal software-only check on analytic sine waves, without field access."""

import json
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import crossing
import seal


def main():
    modules = seal.imports()
    data = modules["zeedata"]
    trial = modules["trials"]
    t = np.arange(data.stamp("2001-01-01"), data.stamp("2001-01-17") + 1, 600)
    v = np.sin(2 * np.pi * (t - t[0]) / 3600.0 / 12.4206)
    samples = {}
    for k, site in enumerate([data.BOUT, *data.TARGETS]):
        z = np.roll(v, 5 * k)
        quality = np.ones_like(t, bool)
        quality[320 + k :: 120] = False
        keep = np.ones_like(t, bool)
        keep[846 + k] = False
        samples[site] = t[keep], z[keep], quality[keep]
    with (
        TemporaryDirectory(dir=seal.BASE) as folder,
        chdir(folder),
        patch.object(trial, "ROOT", Path(folder)),
        patch.dict(data.CALENDAR, {"sine": ("2001-01-01", "2001-01-03", "2001-01-17")}),
    ):
        summary = crossing.replay("sine", samples, modules)
        for step in crossing.STEPS:
            record = json.loads(Path(f"models-sine-{step}.json").read_bytes())
            assert set(record) == set(crossing.CASES)
            for name, row in record.items():
                assert "failure" not in row, (name, row)
                for site in data.TARGETS:
                    assert row["stations"][site]["paired"]["n"] == 2015
                    assert row["stations"][site]["both_00"]["n"] < 2015
            assert len(summary["steps"][str(step)]["candidate"]["blocked_checks"]) == 26
    print(
        "Synthetic interface, missing clock and quality checks passed. No field score."
    )


if __name__ == "__main__":
    main()
