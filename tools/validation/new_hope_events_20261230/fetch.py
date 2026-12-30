"""Read public USGS archive metadata and cache the requested Landsat quality masks."""

from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json
import sys
from catalog import scenes, root

SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"


def fetch(item, asset="qa_pixel"):
    href = item["assets"][asset]["href"]
    assert href.startswith("https://landsateuwest.blob.core.windows.net/landsat-c2/")
    suffix = "" if asset == "qa_pixel" else "_" + asset
    path = root / (item["id"] + suffix + ".tif")
    if path.is_file():
        return path
    try:
        with urlopen(SIGN + "?" + urlencode({"href": href}), timeout=20) as response:
            url = json.load(response)["href"]
            assert url.split("?")[0] == href
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon-local-research"}), timeout=45
        ) as f:
            raw = f.read(32_000_000)
            assert len(raw) < 32_000_000 and raw[:2] in {b"II", b"MM"}
    except HTTPError as err:
        raise RuntimeError(
            f"{item['id']} public access returned HTTP {err.code}"
        ) from None
    path.write_bytes(raw)
    return path


if __name__ == "__main__":
    for item in sorted(scenes, key=lambda r: r["properties"]["datetime"]):
        if len(sys.argv) > 2 and sys.argv[2] == "mask":
            if item["properties"]["datetime"][:10] not in {
                "1986-03-21",
                "1986-04-06",
                "1986-04-22",
                "1986-05-24",
            }:
                continue
            path = fetch(item, "cloud_qa")
        else:
            path = fetch(item)
        print(path.name, path.stat().st_size, flush=True)
