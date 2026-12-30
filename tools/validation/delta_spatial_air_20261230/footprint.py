"""Show location-only interpolation weights at verification channels, without any observations."""

import io
import json
import sys
import tomllib
from pathlib import Path
from zipfile import ZipFile

import shapefile
from gridair import GRID, LL, digest, distances, load, weights


def footprint(file):
    assert digest(file) == load(GRID)["sha256"]
    config = Path("regions/sf-bay-delta/dsm2.toml")
    sites = tomllib.loads(config.read_text())["temp_checks"]
    with ZipFile(file) as z:
        (member,) = [n for n in z.namelist() if n.endswith("channels_centerlines.dbf")]
        with shapefile.Reader(dbf=io.BytesIO(z.read(member))) as table:
            ids = sorted(int(row["id"]) for row in table.iterRecords())
    assert len(set(ids)) == 551
    d = distances(file, ids + [("river", "cosumnes", "MCC"), ("river", "cosumnes", 446)])
    keys = list(LL)
    summary = {"grid_sha256": digest(file), "channels": {}}
    for s in sites:
        row = d[ids.index(s["channel"])]
        by_support = {}
        for name, known in (("airports", keys[:3]), ("all", keys)):
            subset = row[[keys.index(k) for k in known]]
            by_support[name] = {
                mode: dict(zip(known, weights(subset[None, :], mode)[0].tolist(), strict=True))
                for mode in ("I", "D", "N")
            }
        summary["channels"][s["site"]] = {
            "channel": s["channel"],
            "name": s["name"],
            "km": dict(zip(keys, (row / 1000).tolist(), strict=True)),
            "weights": by_support,
        }
    return summary


if __name__ == "__main__":
    print(json.dumps(footprint(Path(sys.argv[1])), indent=2, allow_nan=False))
