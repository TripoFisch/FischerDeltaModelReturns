"""Public station inventory only. Do not use water quality as proxy discharge."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SITES = {"TWI": "380548121390501", "SIS": "380711121323401", "SIE": "380924121301901"}
BASE = (
    "https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items?"
)
HERE = Path(__file__).resolve().parent


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def keep(name, out):
    path = HERE / name
    data = (
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True)
        + "\n"
    ).encode()
    if path.is_file():
        assert data == path.read_bytes(), path.name
    else:
        with path.open("xb") as f:
            f.write(data)


def inventory(cache, online=False):
    assert cache.is_dir() and not cache.resolve().is_relative_to(HERE.parents[2])
    out = {}
    for short, site in SITES.items():
        url = BASE + urlencode(
            {"monitoring_location_id": "USGS-" + site, "limit": 1000, "f": "json"}
        )
        dst = cache / (short + ".json")
        if online and not dst.exists():
            req = Request(
                url,
                headers={
                    "User-Agent": "Sturgeon Delta pump study https://tripofisch.com/sturgeon/"
                },
            )
            with urlopen(req, timeout=18) as resp:
                blob = resp.read(5000000)
            assert (
                len(blob) < 5000000 and json.loads(blob)["type"] == "FeatureCollection"
            )
            with dst.open("xb") as f:
                f.write(blob)
        r = json.loads(dst.read_bytes())
        assert not any(v.get("rel") == "next" for v in r["links"])
        rows = [f["properties"] for f in r["features"]]
        assert r["numberReturned"] == len(rows) < 1000
        assert all(x["monitoring_location_id"] == "USGS-" + site for x in rows)
        p = Counter(x["parameter_code"] + " " + x["parameter_name"] for x in rows)
        out[short] = {
            "site": site,
            "sha256": digest(dst),
            "url": url,
            "series": len(rows),
            "parameters": p,
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    out = inventory(Path(sys.argv[1]), sys.argv[2:] == ["fetch"])
    print(out)
    keep("inventory.json", out)
