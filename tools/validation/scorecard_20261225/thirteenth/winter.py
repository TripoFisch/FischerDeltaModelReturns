"""Additional winter checks, separate from the predeclared two-window reserve."""

import sys
from pathlib import Path
from unittest.mock import patch

from gates import read
from support import save

import period13
import reopen

# No overlap with the development or reserved dates. Keep all four results,
# including periods that do not activate the river-dominated regime.
DATES = {
    "winter23": "2023-01-15",
    "nov23": "2023-11-20",
    "nov22": "2022-11-20",
    "feb24": "2024-02-14",
    "winter25": "2025-01-15",
}
CONTROL = "loop-mid-lower-gates"


def run(method):
    with patch.object(period13, "NL", DATES):
        if method == "get":
            import fresh

            with period13.source("nl", next(iter(DATES))):
                fresh.acquire("nl")
            return
        assert method in (
            "current",
            CONTROL,
            read("frozen", Path(__file__).parent)["nl"],
        )
        for p in DATES:
            try:
                result = reopen.run(p, method)
            except ValueError as err:
                if err.args[0][0] != "coverage":
                    raise
                save("winter_" + method + "_" + p, {"missing": err.args[0][1].tolist()})
                continue
            save("winter_" + method + "_" + p, result)


if __name__ == "__main__":
    run(sys.argv[1])
