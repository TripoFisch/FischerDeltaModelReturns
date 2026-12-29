"""Small French physical-model data extracts. Preserve the DOI and published file checks."""

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
DOI = "10.57745/HJKRYH"
CATALOGUE = "https://entrepot.recherche.data.gouv.fr/api"
URL = CATALOGUE + "/datasets/:persistentId/?persistentId=doi:" + DOI


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, v):
    (HERE / (name + ".json")).write_text(
        json.dumps(v, allow_nan=False, indent=1, default=lambda x: x.item()) + "\n"
    )


def fetch(name, url, limit=3_000_000):
    assert url.startswith(CATALOGUE + "/") and re.fullmatch(r"[a-z0-9-]+", name)
    path = CACHE / (name + ".bin")
    if not path.exists():
        time.sleep(2)
        if sum(p.stat().st_size for p in CACHE.glob("*.bin")) + limit > 20000000:
            raise RuntimeError("limit")
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 physical flume data comparison"},
            timeout=(10, 40),
            stream=True,
        ) as r:
            if r.status_code == 429:
                raise RuntimeError("stop retrievals")
            r.raise_for_status()
            assert urlparse(r.url).scheme == "https"
            data = r.raw.read(limit + 1, decode_content=True)
            assert 0 < len(data) <= limit
            path.write_bytes(data)
            q = {
                "url": url,
                "retrieved": time.time(),
                "status": r.status_code,
                "bytes": len(data),
                "modified": r.headers.get("Last-Modified"),
                "sha256": digest(path),
                "path": path.name,
            }
            path.with_suffix(".receipt").write_text(json.dumps(q, indent=1) + "\n")
    q = json.loads(path.with_suffix(".receipt").read_bytes())
    assert q["url"] == url and digest(path) == q["sha256"]
    return path, q


def catalogue():
    p, _r = fetch("catalogue", URL)
    item = json.loads(p.read_bytes())["data"]
    assert item["persistentUrl"].endswith(DOI)
    info = item["latestVersion"]
    print(
        item["persistentUrl"],
        info["versionNumber"],
        info.get("license"),
        info.get("termsOfUse"),
        len(info["files"]),
    )
    for f in info["files"][:25]:
        d = f["dataFile"]
        print(
            d["id"],
            f.get("directoryLabel"),
            d["filename"],
            d["filesize"],
            d.get("originalFileSize"),
            f["restricted"],
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["catalogue"]:
        catalogue()
