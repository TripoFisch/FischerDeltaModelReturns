"""Wait for the complete horizon, then measure each prespecified contrast."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

from seal_issue import DAY, SITE, check
from panel_files import station_files
from paired_panel import verify
from pressure_messages import require, write


def verify_once(base):
    locked = check(base)
    require(time.time() >= locked["end"], "full horizon is not available")
    archive = base/"targets"
    result = base/"issued-result.json"
    require(not result.exists(), "keep first evaluation")
    station_files(archive, DAY, SITE, True)
    out = verify(base,DAY,SITE,locked["record"],locked["sealed"])
    write(result,out)
    print("full",out["full"],"first",out["first24"])


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    verify_once(**vars(p.parse_args()))
