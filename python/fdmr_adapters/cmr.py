"""NASA's Common Metadata Repository (CMR): the granule search the satellite
adapters share (ecostress, smap, opera). Searching is open; no login.

One answer holds at most `page_size` granules. While more remain, CMR's
answer carries a `CMR-Search-After` header, and the next request sends it
back to get the next page (CMR Search API documentation, "Search After",
https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html). `search`
follows it to the last page, so a busy search is never cut short (#101).
Checked 28 Nov 2026: a 10-granule search at 4 a page came back as 4, 4 and
2, each answer with the header.
"""

from __future__ import annotations

import json
import time
from typing import Any, Protocol
from urllib.parse import urlencode

from . import http

GRANULES = "https://cmr.earthdata.nasa.gov/search/granules.json"
PAGE_SIZE = 500  # granules an answer holds (CMR allows up to 2,000)
MAX_PAGES = 100  # a search running past this many pages stops with an error rather than running on (FDMR's choice)


class Client(Protocol):
    def get_page(self, url: str, search_after: str | None) -> tuple[Any, str | None]:
        """One answer's JSON and its CMR-Search-After header (None without one)."""
        ...


class HttpClient:
    """Asks CMR through fdmr_adapters.http (an adapter's tests pass a recorded client instead)."""

    def get_page(self, url: str, search_after: str | None) -> tuple[Any, str | None]:
        got: dict[str, str] = {}
        body = http.request(url, headers={"CMR-Search-After": search_after} if search_after else None,
                            accept="application/json", reply_headers=got)
        return json.loads(body), got.get("cmr-search-after")


def stamp(t: int) -> str:
    """A time (s) as CMR's temporal search takes it."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def search(params: dict, start: int, end: int, client: Client | None = None, page_size: int = PAGE_SIZE) -> list[dict]:
    """Every granule entry (CMR's JSON) matching `params` (CMR's own, such as
    short_name, version, bounding_box, sort_key) whose time overlaps
    [start, end] (s), from every page."""
    client = client or HttpClient()
    q = urlencode({**params, "temporal": f"{stamp(start)},{stamp(end)}", "page_size": page_size})
    url = f"{GRANULES}?{q}"
    out: list[dict] = []
    after = None
    for _ in range(MAX_PAGES):
        reply, after = client.get_page(url, after)
        entries = reply["feed"]["entry"]
        out += entries
        if not after or len(entries) < page_size:
            return out
    raise RuntimeError(f"CMR search ran past {MAX_PAGES} pages: {url}")
