"""Public monitoring point and time-series metadata only. No observation requests."""

from pathlib import Path
import json, sys
from urllib.request import Request, urlopen
from urllib.parse import urlencode


def path(dataset):
    return (
        "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
        + dataset
        + "/items?"
        + urlencode(
            {"bbox": "-121.505,38.19,-121.39,38.27", "f": "json", "limit": 3000}
        )
    )


SMR = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SMR"


def collect(folder):
    assert folder.is_dir() and not folder.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    station = folder / "smr.html"
    if not station.exists():
        with urlopen(SMR, timeout=20) as response:
            blob = response.read(400000)
        assert len(blob) < 400000 and b"SOUTH MOKELUMNE" in blob
        with station.open("xb") as dest:
            dest.write(blob)

    for dataset in ("monitoring-locations", "time-series-metadata"):
        target = folder / (dataset + ".json")
        if not target.exists():
            req = Request(
                path(dataset),
                headers={
                    "User-Agent": "New Hope stage inventory https://tripofisch.com/sturgeon/"
                },
            )
            with urlopen(req, timeout=25) as f:
                raw = f.read(6000000)
            assert len(raw) < 6000000
            assert json.loads(raw)["type"] == "FeatureCollection"
            with target.open("xb") as handle:
                handle.write(raw)
        rows = json.loads(target.read_bytes())
        print(
            dataset,
            rows.get("numberMatched"),
            rows.get("numberReturned"),
            len(rows["features"]),
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    collect(Path(sys.argv[1]))
