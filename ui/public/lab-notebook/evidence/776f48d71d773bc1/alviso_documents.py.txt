"""Immutable, bounded historical public PDF retrieval with no live station calls."""

import hashlib
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

STORE = Path(os.environ["ST"]) / "lab"
assert Path.cwd().name == "bay_berms_20261229" and STORE.parent.name == "berms"
LINKS = {
    "survey": "https://pubs.usgs.gov/sir/2007/5005/pdf/sir_2007-5005.pdf",
    "diagram": "https://www.southbayrestoration.org/sites/default/files/documents/4-10-2019_4110769_u.s._fish_and_wildlife_service_-_2018_annual_self-monitoring_report_.pdf",
    "prior": "https://www.southbayrestoration.org/sites/default/files/documents/alviso_2005_self-monitoring_rpt.pdf",
    "appendix": "https://www.southbayrestoration.org/sites/default/files/documents/Appendix%20B%20ISP%20Actions%20Final%20EIS_R.pdf",
}
LIMIT = 32 * 1024 * 1024


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def freeze():
    manifest = Path("acquire.sha256")
    for row in manifest.read_text().splitlines():
        h, k = row.split("  ", 1)
        assert Path(k).name == k and sha(Path(k)) == h
    return sha(manifest)


def fetch(name):
    assert name in LINKS
    tag = "receipt-" + name
    path = Path(tag + ".json")
    pdf = STORE / (name + ".pdf")
    assert not path.exists() and not pdf.exists()
    row = {
        "url": LINKS[name],
        "name": pdf.name,
        "identity": freeze(),
        "limit_bytes": LIMIT,
        "valid": False,
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    try:
        with requests.get(
            row["url"], stream=True, timeout=(15, 90), allow_redirects=False
        ) as r:
            row.update(
                status=r.status_code,
                mime=r.headers.get("Content-Type"),
                modified=r.headers.get("Last-Modified"),
            )
            if r.status_code != 200:
                return
            buf = bytearray()
            for block in r.iter_content(65536):
                if len(buf) + len(block) > LIMIT:
                    row["failure"] = "size limit"
                    return
                buf.extend(block)
            row["bytes"] = len(buf)
            if not buf.startswith(b"%PDF-") or b"%%EOF" not in buf[-16384:]:
                row["failure"] = "missing PDF signature or terminator"
                return
            pdf.write_bytes(buf)
            row.update(valid=True, sha256=sha(pdf))
    except requests.RequestException as e:
        row["error"] = type(e).__name__
    finally:
        path.write_text(json.dumps(row, indent=2) + "\n")
        print(
            name,
            row.get("status"),
            row.get("bytes"),
            row.get("failure"),
            row.get("error"),
            row["valid"],
            flush=True,
        )


if __name__ == "__main__":
    for j, k in enumerate(sys.argv[1:]):
        if j:
            time.sleep(3.0)
        fetch(k)
