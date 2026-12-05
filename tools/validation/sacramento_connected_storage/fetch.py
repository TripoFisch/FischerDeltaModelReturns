"""Acquire public mapped bypass geometry with exact bytes and failed requests."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://utility.arcgis.com/usrsvcs/servers/5d56a0c6d8414b29a4769c0c4fbe8536/rest/services/InlandWaters/i12_Flood_Bypasses_2014/MapServer/0"
SOURCES = {
    "metadata": BASE + "?f=pjson",
    "sutter_polygons": BASE
    + "/query?"
    + urlencode(
        {
            "where": "Feature_Name='Sutter Bypass'",
            "outFields": "*",
            "outSR": 4326,
            "returnGeometry": "true",
            "f": "geojson",
        }
    ),
    "item": "https://www.arcgis.com/sharing/rest/content/items/5d56a0c6d8414b29a4769c0c4fbe8536?f=json",
    "catalog": "https://catalog.data.gov/dataset/i12-flood-bypasses-2014",
}


def fetch(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)

    def one(item):
        name, url = item
        row = {"name": name, "url": url, "retrieved_utc": datetime.now(UTC).isoformat()}
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "FDMR-public-research/1.0"}),
                timeout=20,
            ) as reply:
                raw = reply.read()
                row["content_type"] = reply.headers.get("Content-Type")
            path = name + (".html" if name == "catalog" else ".json")
            (folder / path).write_bytes(raw)
            row.update(
                path=path, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)
            )
            if name != "catalog" and "error" in json.loads(raw):
                row["provider_error"] = json.loads(raw)["error"]
        except (OSError, ValueError, TypeError) as exc:
            row["error"] = type(exc).__name__ + ": " + str(exc)
        return row

    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(one, SOURCES.items()))
    (folder / "manifest.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output")
    fetch(p.parse_args().output)
