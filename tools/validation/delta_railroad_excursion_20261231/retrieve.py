"""Optional retrieval of bounded public USGS IV records. Do not replace the frozen hashes."""

import argparse
import hashlib
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

WINDOWS = ["2021-10-01", "2021-11-10", "2021-12-01", "2022-01-10"]


FINAL_WINDOWS = {"2021-12-15": 14, "2022-01-24": 10}


def url(first, days=14):
    end = date.fromisoformat(first) + timedelta(days=days - 1)
    return (
        "https://waterservices.usgs.gov/nwis/iv/?format=rdb&sites=375622121332201,11312676"
        f"&parameterCd=00060,00095,72255&startDT={first}&endDT={end}&siteStatus=all"
    )


def data_digest(data):
    # A USGS generated-at timestamp in the comment block can change on retrieval.
    payload = b"\n".join(
        line for line in data.splitlines() if line and not line.startswith(b"#")
    )
    return hashlib.sha256(payload).hexdigest()


def stage_url(first):
    return (
        url(first)
        .replace("375622121332201,11312676", "11313405,11313315,11312676")
        .replace("00060,00095,72255", "00065")
    )


def figure_url():
    return (
        url("2021-10-16")
        .replace(",11312676", "")
        .replace("00060,00095,72255", "72255")
        .replace("2021-10-29", "2021-10-18")
    )


def requests():
    return (
        [(w, url(w), 700000) for w in WINDOWS]
        + [("figure", figure_url(), 90000)]
        + [("stage-" + w, stage_url(w), 350000) for w in WINDOWS]
        + [(w, url(w, days), 350000) for w, days in FINAL_WINDOWS.items()]
    )


def retrieve(folder):
    folder.mkdir(exist_ok=True)
    meta = {}
    for start, api, limit in requests():
        path = folder / (start + ".rdb")
        if not path.exists():
            proc = subprocess.run(
                [
                    "curl",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--location",
                    "--compressed",
                    "--silent",
                    "--show-error",
                    "--fail",
                    "--retry",
                    "1",
                    "--max-filesize",
                    str(limit),
                    "--max-time",
                    "45",
                    api,
                ],
                capture_output=True,
                check=False,
            )
            raw = proc.stdout
            if proc.returncode or not raw.startswith(b"#") or len(raw) > limit:
                print("Unavailable", start, proc.returncode, len(raw))
                continue
            with path.open("xb") as stream:
                stream.write(raw)
        data = path.read_bytes()
        item = {
            "start": start,
            "url": api,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "data_sha256": data_digest(data),
        }
        print(start, len(data), flush=True)
        meta[start] = item
    (folder / "received.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    retrieve(parser.parse_args().folder)
