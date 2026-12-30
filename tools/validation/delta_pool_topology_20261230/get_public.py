"""Acquire only the configured public pool geometries, outside the repository."""
from pathlib import Path
import sys
import tomllib
from urllib.request import Request, urlopen
from time import sleep
import xml.etree.ElementTree as ET

from fdmr_adapters import osm
from fdmr_adapters.http import USER_AGENT


def elements(region):
    return tomllib.loads((region / "dsm2.toml").read_text())["pool_water"]


def acquire(region, private):
    for _, src in elements(region).items():
        for key in src.get("osm", []):
            path = private / (key.replace("/", "-") + ".xml")
            if path.exists():
                continue
            req = Request(f"{osm.API}/{key}/full", headers={"User-Agent": USER_AGENT})
            with urlopen(req, timeout=28) as resp:
                data = resp.read(12 * 1024**2)
            assert ET.fromstring(data).tag == "osm"
            with path.open("xb") as out:
                out.write(data)
            print(key, len(data), flush=True)
            sleep(1.1)


if __name__ == "__main__":
    acquire(Path(sys.argv[1]), Path(sys.argv[2]))
