"""USDA national progress archive. Read publication pages and only pre-image weeks."""

from urllib.parse import urljoin
import re
from field_sources import public

HOST = "esmis.nal.usda.gov"
INDEX = "https://esmis.nal.usda.gov/publication/crop-progress?page="


def page(number):
    orig = INDEX + str(number)
    raw, record = public(
        orig, "progress-" + str(number) + ".html", 1200000, (HOST,), True
    )
    links = [
        urljoin(orig, f)
        for f in re.findall('href="([^"]+/prog[0-9]{4}\\.(?:txt|pdf))"', raw.decode())
    ]
    assert links and all(
        link.startswith("https://esmis.nal.usda.gov/") for link in links
    )
    return links, record


if __name__ == "__main__":
    for k in (12, 15, 18, 22):
        try:
            links, _ = page(k)
            print(
                k,
                len(links),
                [p.rsplit("/", 1)[1] for p in links if p.endswith(".txt")][:13],
            )
        except (ValueError, OSError, AssertionError) as exc:
            print(k, type(exc).__name__, getattr(exc, "code", None))
            break
