"""Independent USGS storm tide crests in NAVD 88. Never input to a simulation."""

import hashlib
import xml.etree.ElementTree as xml
import zipfile
from datetime import datetime, timedelta, timezone

from support import DATA, save

URL = "https://pubs.usgs.gov/of/2013/1043/downloads/Table3_Sandy.xlsx"
DIGEST = "a4236bf7e1293c7395e9bcd26e2b34f7a815c5c96c9d96baca76a6e80a67cab7"


def load():
    file = DATA / "tenth/Table3_Sandy.xlsx"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == DIGEST
    with zipfile.ZipFile(file) as f:
        texts = [
            "".join(r.itertext())
            for r in xml.fromstring(f.read("xl/sharedStrings.xml"))
        ]
        rows = xml.fromstring(f.read("xl/worksheets/sheet1.xml")).find("{*}sheetData")
    out = {}
    for r in rows[2:]:
        v = {
            c.get("r")[0]: texts[int(x)] if c.get("t") == "s" else x
            for c in r
            for x in [c.findtext("{*}v")]
        }
        if not v.get("A", "").startswith("SSS-"):
            continue
        lat, lon = float(v["D"]), float(v["E"])
        if not (40.35 <= lat <= 40.72 and -74.5 < lon < -73.75):
            continue
        if v.get("H") in (None, "none"):
            continue
        when = datetime(1899, 12, 30, tzinfo=timezone.utc) + timedelta(
            minutes=round(1440 * float(v["I"]))
        )
        out[v["A"]] = [
            lon,
            lat,
            v["G"],
            float(v["H"]) * 0.3048,
            when.isoformat().replace("+00:00", "Z"),
        ]
    return out


if __name__ == "__main__":
    stations = load()
    for k, v in stations.items():
        print(k, *[round(x, 4) if isinstance(x, float) else x for x in v])
    save("stations", {"source": URL, "hash": DIGEST, "sites": stations})
