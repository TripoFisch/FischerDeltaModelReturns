"""Three bounded government queries for daily DTO with no fallback sources."""

import json
import os
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import requests
from fdmr_adapters import cdec

LAB = Path(os.environ["ST"]) / "lab"
WINDOWS = (
    ("2021-01-01", "2021-12-31"),
    ("2023-01-01", "2023-12-31"),
    ("2024-01-01", "2024-09-30"),
)
LIMIT = 1_500_000


def fetch(start, end):
    sensor = cdec.SENSORS["net_outflow"]
    assert sensor.number == 23
    assert cdec.BASE == "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"
    query = {
        "Stations": "DTO",
        "SensorNums": sensor.number,
        "dur_code": "D",
        "Start": start,
        "End": end,
    }
    dest = LAB / ("dto-" + start[:4] + ".json")
    assert not dest.exists()
    rec = {
        "limit": LIMIT,
        "utc": datetime.now(UTC).isoformat(),
        "file": dest.name,
        "params": query,
    }
    try:
        with requests.get(
            cdec.BASE, params=query, timeout=(8, 70), stream=True,
            allow_redirects=False, headers={"User-Agent": "Sturgeon freshwater research"}
        ) as reply:
            rec.update(
                url=reply.url, status=reply.status_code,
                modified=reply.headers.get("Last-Modified"), mime=reply.headers.get("Content-Type")
            )
            if reply.status_code != 200:
                raise ValueError("Unexpected status")
            body = bytearray()
            for block in reply.iter_content(8192):
                if len(body) + len(block) > LIMIT:
                    raise ValueError("Response too large")
                body.extend(block)
            if not body.lstrip().startswith(b"["):
                raise ValueError("Unexpected response type")
            dest.write_bytes(body)
            rec.update(size=len(body), sha256=sha256(body).hexdigest())
    except (ValueError,requests.RequestException) as error:
        rec.update(failure=str(error)[:200])
    return rec


if __name__ == "__main__":
    receipt=Path("dto-requests.json")
    assert not receipt.exists()
    records={}
    for start, end in WINDOWS:
        item=fetch(start,end)
        records[start[:4]]=item
        receipt.write_text(json.dumps(records,sort_keys=True,indent=2)+"\n")
        print(start,item.get("status"),item.get("size"),item.get("failure"),flush=True)
        if "failure" in item:break
        time.sleep(4)
