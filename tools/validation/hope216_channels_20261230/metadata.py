"""Verify spectral product conventions by processing version and use tile sensing time."""

import json, logging, sys
from urllib.request import urlopen
from urllib.parse import urlencode
from datetime import datetime
from time import sleep
import xml.etree.ElementTree as ET
from inputs import PRIVATE, digest
from inventory import inventory, PREFIX

SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign?"


def temporary(url):
    assert url.startswith(PREFIX) and "?" not in url and "fetch" in sys.argv
    with urlopen(SIGN + urlencode(dict(href=url)), timeout=14) as fd:
        signed = json.load(fd)["href"]
    assert signed.split("?")[0] == url
    return signed


def document(item, key):
    assert key in ("product", "granule")
    path = PRIVATE / (item["id"] + "-" + key + ".xml")
    url = item["assets"][key + "-metadata"]["href"]
    if not path.is_file():
        assert "fetch" in sys.argv
        with urlopen(temporary(url), timeout=15) as stream:
            text = stream.read(2500000)
        assert len(text) < 2500000 and b"sig=" not in text.lower()
        assert b"<!ENTITY" not in text.upper() and b"<!DOCTYPE" not in text.upper()
        ET.fromstring(text)
        with path.open("xb") as f:
            f.write(text)
        sleep(0.45)
    return ET.fromstring(path.read_bytes()), dict(url=url, sha256=digest(path))


def catalog_version():
    rows, _ = inventory()
    versions = {}
    for item in rows.values():
        key = item["properties"]["s2:processing_baseline"]
        if key not in versions:
            versions[key] = item
    return versions


def day(item):
    p = item["properties"]
    assert p["proj:epsg"] == 32610
    root, origin = document(item, "granule")
    z = [e.text for e in root.iter() if e.tag.split("}")[-1] == "SENSING_TIME"]
    assert len(z) == 1
    at = datetime.fromisoformat(z[0])
    start = datetime.fromisoformat(p["datetime"])
    assert at.date() == start.date() and abs((at - start).total_seconds()) <= 900.0
    return at, origin


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    for key, item in catalog_version().items():
        try:
            root, res = document(item, "product")
            names = {
                "BOA_QUANTIFICATION_VALUE",
                "BOA_ADD_OFFSET",
                "QUANTIFICATION_VALUE",
                "PROCESSING_BASELINE",
            }
            print(
                key,
                [
                    (e.tag.split("}")[-1], e.attrib, e.text)
                    for e in root.iter()
                    if e.tag.split("}")[-1] in names
                ][:5],
            )
            print(item["properties"]["datetime"], day(item)[0], flush=True)
        except (ValueError, OSError, RuntimeError, KeyError, AssertionError) as ex:
            print(type(ex).__name__, getattr(ex, "code", None), flush=True)
            break
