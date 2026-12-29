"""Preserve public Glasgow thesis receipts. Never redistribute the original document."""

import json
import sys
import time

import requests

from flume_sources import CACHE, HERE, digest, read, save

BASE = "https://theses.gla.ac.uk/"
SOURCES = {
    "wark": (
        "75709/1/13818426.pdf",
        16500000,
        "James Binning Wark, University of Glasgow, 1993",
        "Discharge Assessment in Straight and Meandering Compound Channels",
    ),
}


def document(key):
    short, limit, author, title = SOURCES[key]
    url = BASE + short
    p = CACHE / (key + ".bin")
    if not p.exists():
        start = time.time()
        with requests.get(
            url,
            headers={
                "User-Agent": "Sturgeon/2.1.3 hydraulic laboratory methods reader"
            },
            timeout=(10, 55),
            stream=True,
        ) as r:
            r.raise_for_status()
            assert r.url.startswith(BASE)
            if r.headers.get("Content-Length"):
                assert int(r.headers["Content-Length"]) <= limit
            data = r.raw.read(limit + 1, decode_content=True)
            assert (
                len(data) <= limit
                and data.startswith(b"%PDF")
                and b"%%EOF" in data[-1024:]
            )
            p.write_bytes(data)
            q = {
                "source": url,
                "catalogue": BASE + short.split("/")[0] + "/",
                "author": author,
                "title": title,
                "sha256": digest(p),
                "bytes": len(data),
                "accessed_utc_seconds": start,
                "last_modified": r.headers.get("Last-Modified"),
                "status": r.status_code,
            }
            if (HERE / ("source-" + key + ".json")).exists():
                expected = read("source-" + key)
                assert expected["sha256"] == q["sha256"] and expected["source"] == url
                # Keep the historic byte receipt immutable on a redownload.
                # The new access time belongs only to the separate cache.
                (CACHE / "redownload.json").write_text(json.dumps(q, indent=1) + "\n")
            else:
                save("source-" + key, q)
            p.with_suffix(".receipt").write_bytes(
                (HERE / ("source-" + key + ".json")).read_bytes()
            )
    receipt = read("source-" + key)
    assert p.stat().st_size == receipt["bytes"] and digest(p) == receipt["sha256"]
    assert (
        p.with_suffix(".receipt").read_bytes()
        == (HERE / ("source-" + key + ".json")).read_bytes()
    )
    return p, receipt


if __name__ == "__main__":
    for what in sys.argv[1:]:
        path, q = document(what)
        print(what, q["bytes"], q["sha256"])
