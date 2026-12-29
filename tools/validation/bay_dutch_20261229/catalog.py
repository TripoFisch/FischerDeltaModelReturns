"""Read small public Rijkswaterstaat publication records."""

import datetime as dt
import hashlib
import json
import os
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

INDEXES = {
    "oosterschelde": "https://open.rijkswaterstaat.nl/@75156/compartimentering-oosterschelde-0/",
    "current": "https://open.rijkswaterstaat.nl/open-overheid/@235449/getijmodel-oosterschelde-resultaten/",
    "rijnmond": "https://open.rijkswaterstaat.nl/@55207/getijmodel-rijnmond/",
}
ROOT = Path(os.environ["ST"]) / "lab"
LIMIT = 1_000_000


class Records(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.items.append({k: a[k] for k in ("action", "method") if k in a})
        for k in ("href", "src", "value", "data-url", "data-src", "title", "data-href"):
            val = str(a.get(k, ""))
            if ".pdf" in val.lower() or (
                tag == "input" and a.get("type") == "checkbox" and k == "value"
            ):
                self.items.append(
                    {
                        key: a[key]
                        for key in (
                            "name",
                            "href",
                            "value",
                            "data-url",
                            "src",
                            "data-src",
                            "data-href",
                            "title",
                        )
                        if key in a
                    }
                )
                break


def digest(record):
    return hashlib.sha256(record).hexdigest()


def main():
    manifest = {}
    for name, url in INDEXES.items():
        dst = ROOT / f"{name}.html"
        assert not dst.exists()
        item = {"url": url, "utc": dt.datetime.now(dt.UTC).isoformat()}
        manifest[name] = item
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "Sturgeon tidal archive review"}),
                timeout=25,
            ) as f:
                raw = f.read(LIMIT + 1)
                assert f.status == 200 and len(raw) <= LIMIT
                item.update(
                    status=f.status,
                    observed_url=f.url,
                    size=len(raw),
                    sha256=digest(raw),
                    content_type=f.headers.get("Content-Type"),
                )
                dst.write_bytes(raw)
                parser = Records()
                parser.feed(raw.decode("utf-8", errors="replace"))
                print(name, f.url, len(raw), parser.items[:4], flush=True)
        except (OSError, ValueError) as e:
            item.update(failure=str(e))
            if isinstance(e, HTTPError):
                item["status"] = e.code
            print(name, str(e), flush=True)
        time.sleep(2)
    Path("catalog.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
