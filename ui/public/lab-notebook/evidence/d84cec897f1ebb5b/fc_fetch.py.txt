"""Private source copy for reading public measurements from CaltechTHESIS."""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
SOURCE = "https://thesis.caltech.edu/9180/"
DOI = "10.7907/8D5C-BV11"
PDF = "Fischer_hb_1966.pdf"
LIMIT = 54287375
ARCHIVE = CACHE / "laboratory.pdf"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(key, base=HERE):
    return json.loads((base / (key + ".json")).read_bytes())


def save(key, v):
    (HERE / (key + ".json")).write_text(
        json.dumps(v, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def now():
    return datetime.now(UTC).isoformat()


def request(url, target, limit):
    receipt = target.with_suffix(".receipt")
    assert not target.exists() and not receipt.exists()
    for _ in range(3):
        parts = urlsplit(url)
        assert parts.scheme == "https" and parts.netloc in (
            "thesis.caltech.edu",
            "thesis.library.caltech.edu",
        )
        assert parts.path.startswith("/9180/") and not parts.query
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 historical flume study"},
            allow_redirects=False,
            stream=True,
            timeout=(10, 75),
        ) as reply:
            print(
                reply.status_code, url, reply.headers.get("Content-Length"), flush=True
            )
            if reply.is_redirect:
                url = urljoin(url, reply.headers["Location"])
                continue
            reply.raise_for_status()
            assert reply.status_code == 200
            if target == ARCHIVE:
                assert int(reply.headers.get("Content-Length", LIMIT)) == LIMIT
            body = reply.raw.read(limit + 1, decode_content=True)
            assert 0 < len(body) <= limit
            if target == ARCHIVE:
                assert body.startswith(b"%PDF") and len(body) == LIMIT
            record = {
                "url": url,
                "retrieved": now(),
                "bytes": len(body),
                "status": 200,
                "modified": reply.headers.get("Last-Modified"),
                "sha256": sha256(body).hexdigest(),
            }
        target.write_bytes(body)
        receipt.write_text(json.dumps(record, indent=1) + "\n")
        print(target.name, len(body), record["sha256"])
        return
    raise ValueError("unexpected redirect")


def acquire():
    index = CACHE / "catalog.html"
    if not index.exists():
        request(SOURCE, index, 400000)
    doc = index.read_text()
    assert DOI.lower() in doc.lower()
    links = [
        urljoin(SOURCE, t) for t in re.findall('href="([^"]+)"', doc) if t.endswith(PDF)
    ]
    assert len(set(links)) == 1
    request(links[0], ARCHIVE, LIMIT)


def receipts():
    records = {}
    for p in (CACHE / "catalog.html", ARCHIVE):
        row = json.loads(p.with_suffix(".receipt").read_bytes())
        assert row["sha256"] == digest(p) and row["bytes"] == p.stat().st_size <= LIMIT
        records[p.name] = row
    return records


if __name__ == "__main__":
    if sys.argv[1] == "acquire":
        acquire()
    elif sys.argv[1] == "records":
        save("source", {"doi": DOI, "receipts": receipts()})
    else:
        raise ValueError("action")
