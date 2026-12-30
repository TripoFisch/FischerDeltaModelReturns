"""Retrieve the approved public CDEC archive only.

Run from a network-isolated research worker with public CDEC access only.
If CDEC revisions change the source, preserve the original score and obtain
the archived bytes. Never replace observations or use them as model inputs.
"""

import hashlib
import json
import sys
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
LIMIT = 4 * 1024 * 1024


def restore(folder):
    directory = folder / "web"
    directory.mkdir(exist_ok=True)
    for name, record in json.loads((HERE / "report.json").read_bytes())[
        "receipts"
    ].items():
        url = record["url"]
        if (
            not url.startswith(ROOT)
            or Path(name).name != name
            or not name.endswith(".json")
        ):
            raise ValueError("Unexpected archive")
        target = directory / name
        if target.exists():
            data = target.read_bytes()
        else:
            request = Request(
                url,
                headers={
                    "User-Agent": "Sturgeon-water-science/2.1.4 (educational research)"
                },
            )
            with urlopen(request, timeout=15) as response:
                data = response.read(LIMIT)
            sleep(0.5)
        if len(data) >= LIMIT or hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(
                "Different bytes for " + name + ". Use the recorded vintage."
            )
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(data)
        meta = target.with_suffix(".json.meta")
        if not meta.exists():
            with meta.open("x") as stream:
                stream.write(json.dumps(record, indent=2) + "\n")
        if json.loads(meta.read_bytes()) != record:
            raise ValueError("Changed receipt for " + name)


if __name__ == "__main__":
    restore(Path(sys.argv[1]))
