"""Download named public records to the private scratch directory only."""

import sys
from pathlib import Path
from urllib.request import Request, urlopen
import json
from hashlib import sha256
from urllib.error import HTTPError


def cache(pair):
    key, url = pair
    dst = Path(sys.argv[1]) / (key + (".html" if key == "twitchell" else ".pdf"))
    try:
        if not dst.exists():
            req = Request(
                url,
                headers={
                    "User-Agent": "Sturgeon flood history research https://tripofisch.com/sturgeon/"
                },
            )
            with urlopen(req, timeout=25) as f:
                if int(f.headers.get("content-length", 0)) > 60000000:
                    raise ValueError(
                        "large response " + str(f.headers["content-length"])
                    )
                raw = f.read(60000001)
                if len(raw) > 60000000 or (
                    b"3,636" not in raw
                    if key == "twitchell"
                    else not raw[:8].startswith(b"%PDF")
                ):
                    raise ValueError(("size or type", len(raw), raw[:16]))
                with dst.open("xb") as out:
                    out.write(raw)
        print(key, dst.stat().st_size, sha256(dst.read_bytes()).hexdigest(), flush=True)
    except HTTPError as ex:
        if key != "ops" or ex.code != 404:
            raise
        print("Emergency plan not retrievable", ex.code)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    folder = Path(sys.argv[1])
    assert folder.is_dir() and not folder.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    for key, source in json.loads(
        Path(__file__).with_name("sources.json").read_bytes()
    ).items():
        cache((key, source))
