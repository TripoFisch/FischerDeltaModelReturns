"""Public vertical datum transformation. No observation, forecast or fitted elevation."""

from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
import sys
from sources216 import CACHE, read, digest

NCAT = "https://geodesy.noaa.gov/api/ncat/llh?"


def location():
    lon, lat = read(CACHE / "site.json")["geometry"]["coordinates"][:2]
    assert -121.67 < lon < -121.62 and 38.66 < lat < 38.70
    return lon, lat


def query(x, y, h, reverse=False):
    a, b = ("NGVD29", "NAVD88") if not reverse else ("NAVD88", "NGVD29")
    return NCAT + urlencode(
        dict(
            lat=f"{y:.8f}",
            lon=f"{x:.8f}",
            inDatum="NAD83(2011)",
            outDatum="NAD83(2011)",
            orthoHt=f"{h:.6f}",
            inVertDatum=a,
            outVertDatum=b,
        )
    )


def request(url, name):
    p = CACHE / (name + ".json")
    if not p.exists():
        if "fetch" not in sys.argv:
            raise FileNotFoundError
        assert url.startswith(NCAT)
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon educational hydrology"}),
            timeout=18,
        ) as f:
            raw = f.read(120000)
        assert len(raw) < 120000
        assert isinstance(json.loads(raw), dict)
        with p.open("xb") as f:
            f.write(raw)
    return read(p), dict(url=url, sha256=digest(p))


if __name__ == "__main__":
    q = query(*location(), -3.41 * 0.3048)
    try:
        raw, proof = request(q, "zero")
        print(q)
        print(
            {
                k: v
                for k, v in raw.items()
                if any(
                    n in k.lower()
                    for n in ("datum", "ortho", "vert", "err", "src", "version")
                )
            }
        )
    except (OSError, ValueError) as e:
        print(type(e).__name__, getattr(e, "code", None))
