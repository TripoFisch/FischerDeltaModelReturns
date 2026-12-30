"""Explicit, bounded subset when catalog byte counts differ from object headers."""

from urllib.request import Request, urlopen
from time import sleep
import sys
from sources216 import CACHE, digest, read
from tiles216 import targets


def limits():
    inventory = targets()
    current = read(CACHE / "current-lidar.json")
    initial = sum(r["sizeInBytes"] + 1 for _, r, p in inventory)
    reduced = [(k, r, p) for k, r, p in inventory if k.startswith("w2185")]
    extra = sum(current[k]["length"] + 1 for k, r, p in reduced)
    assert initial + extra < 39_000_000
    return reduced, current, dict(initial_cap=initial, extra_cap=extra)


def retrieve():
    reduced, current, caps = limits()
    print(caps, flush=True)
    for k, r, p in reduced:
        if p.exists():
            continue
        size = current[k]["length"]
        url = r["downloadURL"]
        try:
            with urlopen(Request(url), timeout=50) as f:
                assert f.url == url and int(f.headers["Content-Length"]) == size
                assert f.headers.get("Last-Modified") == current[k]["modified"]
                raw = f.read(size + 1)
            assert len(raw) == size and raw[:4] == b"LASF"
            with p.open("xb") as g:
                g.write(raw)
            print(k, size, digest(p), flush=True)
            sleep(0.8)
        except (OSError, ValueError, AssertionError) as e:
            print(k, type(e).__name__, getattr(e, "code", None), flush=True)
            if getattr(e, "code", None) in (403, 429):
                break


if __name__ == "__main__":
    assert "fetch" in sys.argv
    retrieve()
