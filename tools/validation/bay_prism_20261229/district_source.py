"""A single capped retrieval of a public USACE historical chapter."""

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

SRC = "https://www.spn.usace.army.mil/Portals/68/docs/Dredging/LMTS/1975/1975-11.pdf"
STORE = Path(os.environ["ST"])
path = STORE / "1975-11.pdf"
limit = 40_000_000


def main():
    receipt = {"url": SRC, "visit": dt.datetime.now(dt.UTC).isoformat(), "limit": limit}
    assert not path.exists()
    try:
        with urlopen(
            Request(SRC, headers={"User-Agent": "Sturgeon Bay study"}), timeout=40
        ) as f:
            data = f.read(limit + 1)
            receipt["status"] = f.status
            receipt["response_url"] = f.url
            if len(data) > limit or not data.startswith(b"%PDF") or f.status != 200:
                raise ValueError("not a bounded PDF")
            receipt.update(
                sha256=hashlib.sha256(data).hexdigest(),
                size=len(data),
                last_modified=f.headers.get("Last-Modified"),
            )
            path.write_bytes(data)
    except (OSError, ValueError) as exc:
        receipt["failure"] = str(exc)
    Path("district-source.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
