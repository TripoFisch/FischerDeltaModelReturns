"""Read static metadata for county-identified station YBY. Ignore live links."""

from urllib.request import Request, urlopen
import re
from html import unescape
from sources216 import CACHE

URL = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=YBY"


def lookup():
    p = CACHE / "station-YBY.html"
    if not p.exists():
        with urlopen(
            Request(URL, headers={"User-Agent": "Sturgeon hydrology study"}), timeout=15
        ) as f:
            assert f.url == URL
            b = f.read(350000)
        assert len(b) < 350000
        with p.open("xb") as h:
            h.write(b)
    raw = re.sub(
        r"<(style|script).*?</\1>",
        " ",
        p.read_text(errors="replace"),
        flags=re.I | re.S,
    )
    return unescape(re.sub("<[^>]*>", " ", raw))


if __name__ == "__main__":
    text = " ".join(lookup().split())
    for pattern in (r"NAVD|NGVD", r"datum", r"elevation", r"Woodland", r"11453000"):
        match = re.search(pattern, text, re.I)
        if match:
            print(text[match.start() - 40 : match.start() + 102])
