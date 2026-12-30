"""Record object lengths before trying a smaller subset of revised files."""

from urllib.request import Request, urlopen
from tiles216 import targets
from sources216 import CACHE
import json


def headers():
    out = {}
    for name, item, file in targets():
        u = item["downloadURL"]
        with urlopen(Request(u, method="HEAD"), timeout=18) as r:
            assert u == r.url and r.status == 200
            out[name] = dict(
                length=int(r.headers["Content-Length"]),
                modified=r.headers.get("Last-Modified"),
                catalog=item["sizeInBytes"],
                tag=r.headers.get("ETag"),
                available=file.exists(),
            )
        print(
            name,
            out[name]["length"],
            out[name]["catalog"],
            out[name]["modified"],
            file.exists(),
            flush=True,
        )
    target = CACHE / "current-lidar.json"
    if not target.exists():
        with target.open("x") as f:
            json.dump(out, f)


if __name__ == "__main__":
    headers()
