"""Retain no-data messages as missing sites. Preserve all original gates."""

import sys
from unittest.mock import patch

import numpy as np

import june_water
import pier_transfer
from pier_sources_fixed import digest, raw

ABSENT = {"9414750-June-2023.json", "9414290-June-2024.json"}


def wrapped(row, reveal):
    if row["file"] not in ABSENT:
        data, notes = june_water.frame(row, reveal)
        return data, dict(notes, status="provided")
    file = june_water.ROOT / row["file"]
    assert row["complete"] and digest(file) == row["sha256"] and row["bytes"] == 115
    payload = raw(file)
    assert set(payload) == {"error"} and payload["error"]["message"].lower().startswith(
        "no data was found."
    )
    try:
        june_water.frame(row, False)
    except KeyError as exc:
        assert exc.args == ("metadata",)
    else:
        raise AssertionError("No-data branch unexpectedly succeeded")
    return np.full((28 * 240, 2), np.nan), {
        "status": "unavailable",
        "site": row["site"],
        "year": row["year"],
        "valid": 0,
        "blanks": None,
        "bytes": row["bytes"],
        "original_failure": "missing metadata",
    }


if __name__ == "__main__":
    assert sys.argv[1:] in (["--inventory"], ["--measure"])
    original = june_water.frame

    def frame(row, reveal):
        with patch.object(june_water, "frame", original):
            return wrapped(row, reveal)

    with patch.object(june_water, "frame", frame):
        if sys.argv[1:] == ["--inventory"]:
            june_water.inventory()
        else:
            pier_transfer.run(False)
