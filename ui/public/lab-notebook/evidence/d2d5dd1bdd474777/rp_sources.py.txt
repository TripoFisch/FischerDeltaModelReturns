"""Read original public metadata and a bounded measurement table from Zenodo."""

import json
import os
import re
import sys
import time
from datetime import UTC, datetime
from hashlib import md5, sha256
from pathlib import Path
from urllib.parse import urlparse

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
RECORD = "https://zenodo.org/api/records/13980275"
DOI = "10.5281/zenodo.13980275"


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, record):
    (HERE / (name + ".json")).write_text(
        json.dumps(record, allow_nan=False, indent=1, default=lambda x: x.item()) + "\n"
    )


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def fetch(name, url, limit=1_000_000):
    assert url.startswith(
        (RECORD, "https://zenodo.org/api/records/13980276/files/")
    ) and re.fullmatch(r"[a-z0-9-]+", name)
    path = CACHE / (name + ".bin")
    receipt = CACHE / (name + ".receipt")
    if not path.exists():
        assert (
            limit <= 15_000_000
            and limit + sum(p.stat().st_size for p in CACHE.glob("*.bin")) <= 30_000_000
        )
        time.sleep(4)
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 river flume study"},
            timeout=(15, 55),
            stream=True,
        ) as response:
            assert urlparse(response.url).scheme == "https"
            if response.status_code == 429:
                raise RuntimeError("Rate limited, stop here")
            raw = response.raw.read(limit + 1, decode_content=True)
            assert len(raw) <= limit
            path.write_bytes(raw)
            receipt.write_text(
                json.dumps(
                    {
                        "url": url,
                        "retrieved": datetime.now(UTC).isoformat(),
                        "status": response.status_code,
                        "size": len(raw),
                        "sha256": digest(path),
                    },
                    indent=1,
                )
                + "\n"
            )
    info = json.loads(receipt.read_bytes())
    assert (
        info["url"] == url
        and info["sha256"] == digest(path)
        and path.stat().st_size == info["size"]
    )
    return path, info


def info():
    p, r = fetch("metadata", RECORD)
    if r["status"] != 200:
        print(r)
        return
    doc = json.loads(p.read_bytes())
    assert doc["conceptdoi"] == DOI and doc["doi"] == "10.5281/zenodo.13980276"
    meta = doc["metadata"]
    files = {
        f["key"]: {"size": f["size"], "checksum": f["checksum"]} for f in doc["files"]
    }
    fields = {
        key: meta.get(key)
        for key in ("title", "license", "publication_date", "access_right")
    }
    print(fields, files)
    assert meta["access_right"] == "open" and meta["license"]["id"] == "apache2.0"
    [entry] = doc["files"]
    name = entry["key"]
    assert name == "All_Obstacles-241023-zenodo.xlsx"
    path, receipt = fetch("measurements", entry["links"]["self"], entry["size"])
    assert receipt["status"] == 200 and receipt["size"] == entry["size"]
    # Verify the depositor's file digest in addition to a local SHA256.
    assert (
        "md5:" + md5(path.read_bytes(), usedforsecurity=False).hexdigest()
        == entry["checksum"]
    )
    save(
        "sources",
        {
            "doi": DOI,
            "version": doc["doi"],
            "metadata": r,
            "fields": fields,
            "files": files,
            "input": receipt,
        },
    )


def workbook():
    from io import BytesIO
    from zipfile import ZipFile

    import openpyxl

    path = CACHE / "measurements.bin"
    assert read("sources")["input"]["sha256"] == digest(path)
    b = path.read_bytes()
    with ZipFile(BytesIO(b)) as z:
        assert sum(f.file_size for f in z.infolist()) < 10_000_000
    return openpyxl.load_workbook(
        BytesIO(b), read_only=True, data_only=True, keep_links=False
    )


def overview():
    book = workbook()
    for s in book:
        print(s.title, s.max_row, s.max_column)
        for row in s.iter_rows(min_row=1, max_row=2, values_only=True):
            print([str(v)[:60] for v in row][:24])
    book.close()


if __name__ == "__main__":
    assert sys.argv[1:] == ["info"]
    info()
    overview()
