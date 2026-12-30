"""Capture only the three public station metadata cards. No sensor readings."""

import hashlib
import sys
from pathlib import Path
from urllib.request import Request, urlopen

CODES = ("SSI", "EMM", "CSE")
URL = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="


def fetch(folder):
    for code in CODES:
        p = folder / (code + ".html")
        if not p.exists():
            u = URL + code
            with urlopen(
                Request(u, headers={"User-Agent": "SturgeonResearch/2.1"}), timeout=20
            ) as r:
                assert r.status == 200 and r.geturl() == u
                data = r.read(1000000)
            assert code.encode() in data and b"Latitude" in data and len(data) < 1000000
            with p.open("xb") as stream:
                stream.write(data)
        print(code, hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
