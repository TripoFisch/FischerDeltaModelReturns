"""Six mapped, bounded tiles across the canal and adjoining western plateau."""

import sys
from pathlib import Path
from urllib.request import Request, urlopen
from time import sleep
from sources216 import HERE, CACHE, read, digest

ROOT = Path(sys.argv[2])
NAME = "CA_NoCAL_3DEP_Supp_Funding_2018_D18"
BRANCH = (
    "https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/"
    + NAME
    + "/CA_NoCAL_Wildfires_B5a_2018/LAZ/"
)


def targets():
    path = ROOT / "flooddrainage" / "lidar.json"
    prior = read(HERE.parent / "delta_flood_drainage_20261230" / "survey.json")
    assert digest(path) == prior["sha256"]["lidar.json"]
    rows = {v["title"].split()[-1]: v for v in read(path)["items"]}
    selected = []
    for x in (2184, 2185):
        for y in (2034, 2035, 2036):
            tile = f"w{x}n{y}"
            r = rows[tile]
            url = r["downloadURL"]
            assert url.startswith(BRANCH) and url.endswith("_" + tile + ".laz")
            selected.append((tile, r, CACHE / (tile + ".laz")))
    assert sum(r["sizeInBytes"] for n, r, p in selected) < 32000000
    return selected


def acquire():
    for name, r, p in targets():
        if p.exists():
            continue
        try:
            size = r["sizeInBytes"]
            u = r["downloadURL"]
            with urlopen(
                Request(u, headers={"User-Agent": "Sturgeon research"}), timeout=30
            ) as src:
                assert src.url == u
                b = src.read(size + 1)
            assert len(b) == size and b[:4] == b"LASF"
            with p.open("xb") as f:
                f.write(b)
            print(name, size, flush=True)
            sleep(0.85)
        except (OSError, ValueError, AssertionError) as e:
            print(name, type(e).__name__, getattr(e, "code", None), flush=True)
            if getattr(e, "code", None) in (403, 429):
                break


if __name__ == "__main__":
    assert "fetch" in sys.argv
    acquire()
