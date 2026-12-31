"""Bounded, immutable acquisition of one specified public NOAA forecast on Bay."""

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from fdmr_adapters.http import USER_AGENT
from fdmr_plugins.fvcom.layout import read_layout

ORIGIN = "https://noaa-nos-ofs-pds.s3.amazonaws.com/sfbofs/netcdf/2026/12/31/"
PREFIX = "sfbofs.t03z.20261231.fields.f"
FIRST = 4
SUPPORT = range(4, 18)
PROPERTIES = (4, 8, 12, 16)
CAP = 320_000_000
FILE_BYTES = 56_605_561


def ensure(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def name(lead):
    ensure(lead in SUPPORT, "unregistered forecast lead")
    return f"{PREFIX}{lead:03d}.nc"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("unexpected NOAA redirect")


def read(folder, k, wet=False):
    path = folder / "acquisition.json"
    entries = json.loads(path.read_bytes())["entries"] if path.is_file() else {}
    record = entries[str(k) + ("-wet" if wet else "")]
    ensure(
        record["file"] == name(k) + (".wet" if wet else ".part" if k != FIRST else ""),
        "unexpected file",
    )
    f = folder / record["file"]
    ensure(f.is_file() and not f.is_symlink(), "missing source")
    raw = f.read_bytes()
    ensure(digest(raw) == record["sha256"] and len(raw) == record["bytes"], "modified public data")
    return raw, record["start"]


def acquire(folder, lead, wet=False):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    log = folder / "acquisition.json"
    receipt = (
        json.loads(log.read_bytes())
        if log.exists()
        else {"entries": {}, "failures": [], "charged": 0}
    )

    def commit():
        raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode()
        log.write_bytes(raw)

    request_id = str(lead) + ("-wet" if wet else "")
    if request_id in receipt["entries"]:
        read(folder, lead, wet)
        return
    key = name(lead)
    url = ORIGIN + key
    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "identity"}
    if lead == FIRST:
        ensure(not wet, "first wet flags already included")
        lo, hi = 0, FILE_BYTES
    else:
        read(folder, FIRST)
        names = (
            ("time", "zeta", "u", "v", "temp", "salinity")
            if lead in PROPERTIES
            else ("time", "zeta", "u", "v")
        )
        if wet:
            names = ("wet_nodes", "wet_cells")
        layout = read_layout(folder / name(FIRST), names=names)
        lo, hi = layout.span(names)
        headers["Range"] = f"bytes={lo}-{hi - 1}"
    remaining = CAP - receipt["charged"]
    ensure(hi - lo <= remaining, "registered download limit")
    # No retry loop. Charge a failed or interrupted partial request conservatively.
    receipt["charged"] += hi - lo
    commit()
    request = Request(url, headers=headers)
    stamp = datetime.now(UTC).isoformat(timespec="seconds")
    try:
        with build_opener(NoRedirect).open(request, timeout=35) as r:
            ensure(r.status == (200 if lead == FIRST else 206) and r.url == url, "wrong response")
            if lead != FIRST:
                ensure(
                    r.headers.get("Content-Range") == f"bytes {lo}-{hi - 1}/{FILE_BYTES}",
                    "unexpected range",
                )
            ensure(int(r.headers.get("Content-Length", "0")) == hi - lo, "unexpected size")
            raw = r.read(hi - lo)
            ensure(len(raw) == hi - lo, "incomplete download")
            etag = r.headers.get("ETag")
    except Exception as ex:
        if isinstance(ex, HTTPError):
            # No response body was consumed on an HTTP status failure.
            receipt["charged"] -= hi - lo
        receipt["failures"].append(
            {
                "url": url,
                "utc": stamp,
                "outcome": type(ex).__name__,
                "status": getattr(ex, "code", None),
            }
        )
        commit()
        raise
    path = folder / (key + (".wet" if wet else ".part" if lead != FIRST else ""))
    with path.open("xb") as fh:
        fh.write(raw)
    receipt["entries"][request_id] = {
        "lead": lead,
        "file": path.name,
        "url": url,
        "utc": stamp,
        "start": lo,
        "bytes": len(raw),
        "sha256": digest(raw),
        "etag": etag,
    }
    commit()
    print(lead, len(raw), digest(raw), receipt["charged"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--all", action="store_true")
    a = parser.parse_args()
    for k in SUPPORT if a.all else (FIRST,):
        acquire(a.folder, k)
        if a.all:
            time.sleep(1)
        if a.all and k != FIRST:
            acquire(a.folder, k, True)
            time.sleep(1)
