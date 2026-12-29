"""Match coordinates in approved JSON form for the original launch script.

The frozen trial aborted before returning a development station. The only
difference was a tuple/list mismatch on JSON roundtrip. No forecasts were made.
"""

import json
import sys
from unittest.mock import patch

import trial
from fetch_gates import lock
from meter_support import unpack


def canonical(row, reveal):
    y, meta = unpack(row, reveal)
    meta["locations"] = [list(pair) for pair in meta["locations"]]
    assert json.loads(json.dumps(meta)) == meta
    return y, meta


if __name__ == "__main__":
    lock("repair.sha256")
    with patch.object(trial, "unpack", canonical):
        trial.main(sys.argv[1])
