"""Survey National Map product coverage, independently of salinity scores."""

from pathlib import Path
import requests, json, hashlib, time, os
from datetime import datetime, timezone
from sherman import HERE, SCR, save

URL = "https://tnmaccess.nationalmap.gov/api/v1/products"
if __name__ == "__main__":
    result = {}
    for select in [
        "Digital Elevation Model (DEM) 1 meter",
        "Lidar Point Cloud (LPC)",
        "National Elevation Dataset (NED) 1/3 arc-second",
    ]:
        r = requests.get(
            URL,
            params=dict(
                bbox="-121.698,37.995,-121.664,38.0152", datasets=select, max=100
            ),
            timeout=45,
        )
        if r.status_code != 200:
            print(select, r.status_code, r.text[:100])
            continue
        a = r.json()
        print(select, a.get("total"), str(a.get("errors", ""))[:70])
        rows = a.get("items", [])
        for k in rows[:4]:
            print(k["title"], k.get("publicationDate"), k.get("downloadURL"))
        key = select.split()[0]
        (SCR / ("elev-" + key + ".json")).write_bytes(r.content)
        result[key] = dict(
            source=r.url,
            total=a.get("total"),
            sha=hashlib.sha256(r.content).hexdigest(),
            products=[
                {
                    k: obj.get(k)
                    for k in (
                        "title",
                        "publicationDate",
                        "lastUpdated",
                        "boundingBox",
                        "downloadURL",
                        "metaUrl",
                        "sourceId",
                    )
                }
                for obj in rows
            ],
        )
        save("dutch-elevation-catalog.json", result)
        time.sleep(1.5)
