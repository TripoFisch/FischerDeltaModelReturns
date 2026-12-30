import sys
from pathlib import Path
from urllib.request import Request, urlopen

from measure import digest

URL = "https://pubs.usgs.gov/of/2003/ofr03378/ofr03378.pdf"


def fetch(cache):
    dest = cache / "east.pdf"
    if not dest.exists():
        assert cache.is_dir() and not cache.resolve().is_relative_to(
            Path(__file__).resolve().parents[3]
        )
        req = Request(
            URL,
            headers={
                "User-Agent": "Sturgeon hydrologic research https://tripofisch.com/sturgeon/"
            },
        )
        with urlopen(req, timeout=50) as response:
            data = response.read(18000000)
        assert len(data) < 18000000 and data.startswith(b"%PDF")
        with dest.open("xb") as f:
            f.write(data)
    return dest


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(digest(fetch(Path(sys.argv[1]))))
