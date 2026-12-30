"""Check or recover the fixed public archive. Never refresh an existing score."""

import json
import sys
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from water import HERE, digest


def recover(folder):
    web = folder / "web"
    web.mkdir(exist_ok=True)
    sources = json.loads((HERE / "flow.json").read_bytes())["receipts"]
    sources.update(json.loads((HERE / "map.json").read_bytes())["sources"])
    for name, meta in sources.items():
        url = urlsplit(meta["url"])
        if (
            Path(name).name != name
            or url.scheme != "https"
            or url.netloc not in {"cdec.water.ca.gov", "api.waterdata.usgs.gov"}
        ):
            raise ValueError("Unexpected public source")
        p = web / name
        if not p.exists():
            import hashlib

            request = Request(
                meta["url"],
                headers={
                    "User-Agent": "Sturgeon-water-science/2.1.4 (educational research)"
                },
            )
            with urlopen(request, timeout=15) as f:
                payload = f.read(4 * 1024 * 1024)
            sleep(0.5)
            if hashlib.sha256(payload).hexdigest() != meta["sha256"]:
                raise ValueError(
                    "Different public vintage for " + name + ". Supply recorded bytes."
                )
            with p.open("xb") as out:
                out.write(payload)
        if digest(p) != meta["sha256"]:
            raise ValueError("Changed observation file")
        info = p.with_suffix(p.suffix + ".meta")
        if not info.exists():
            with info.open("x") as out:
                out.write(json.dumps(meta, indent=2) + "\n")
        current = json.loads(info.read_bytes())
        if any(current[k] != v for k, v in meta.items()):
            raise ValueError("Different archive receipt")


if __name__ == "__main__":
    recover(Path(sys.argv[1]))
