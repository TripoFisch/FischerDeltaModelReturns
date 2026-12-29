"""Bounded CDEC public archive acquisition. Offline replays use checksums."""

from __future__ import annotations

import json
import os
import re
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import requests

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ["SCR"])
ROOT = HERE.parents[2]
BASE = "https://cdec.water.ca.gov/dynamicapp/"
FORM = BASE + "staSearch"


def now():
    return datetime.now(UTC).isoformat()


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(name, base=HERE):
    return json.loads((base / (name + ".json")).read_bytes())


def save(key, val):
    (HERE / (key + ".json")).write_text(
        json.dumps(val, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def fetch(name, url, max_bytes=3500000):
    assert re.fullmatch(r"[a-z0-9-]+", name)
    assert url.startswith(BASE) and "2025-" not in url
    p = CACHE / (name + ".bin")
    receipt = CACHE / (name + ".receipt")
    if not receipt.exists():
        assert not p.exists()
        assert len(list(CACHE.glob("*.receipt"))) < 32
        time.sleep(1)
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 Feather River heat study"},
            stream=True,
            allow_redirects=False,
            timeout=(10, 45),
        ) as response:
            response.raise_for_status()
            assert response.status_code == 200
            content = response.raw.read(max_bytes + 1, decode_content=True)
            assert 0 < len(content) <= max_bytes
            meta = {
                "url": url,
                "retrieved": now(),
                "status": response.status_code,
                "modified": response.headers.get("Last-Modified"),
                "bytes": len(content),
                "sha256": sha256(content).hexdigest(),
            }
        p.write_bytes(content)
        receipt.write_text(json.dumps(meta, indent=1) + "\n")
    item = json.loads(receipt.read_bytes())
    assert (
        item["url"] == url
        and item["sha256"] == digest(p)
        and item["bytes"] <= max_bytes
    )
    return item


def spec(keyword, query):
    return BASE + keyword + "?" + urlencode(query)


if __name__ == "__main__":
    print(fetch("search", FORM, 850000))
