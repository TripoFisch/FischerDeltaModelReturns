"""Read indexed technical PDFs using bounded HTTPS, one named report per job."""

import sys

from catalog import ROOT, HTTPError, Path, Request, digest, dt, json, urlopen

PAPERS = {
    "z88": "https://www.vliz.be/imisdocs/publications/ocrd/116487.pdf",
    "design": "https://www.vliz.be/imisdocs/publications/ocrd/242069.pdf",
}


def fetch(name, source):
    dst = ROOT / (name + ".pdf")
    receipt = Path(name + "-receipt.json")
    assert not dst.exists() and not receipt.exists()
    limit = 80_000_000
    item = {
        "url": source,
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "byte_limit": limit,
    }
    try:
        with urlopen(
            Request(
                source, headers={"User-Agent": "Sturgeon physical tide archive review"}
            ),
            timeout=90,
        ) as f:
            if int(f.headers.get("Content-Length") or 0) > limit:
                raise ValueError("large PDF")
            raw = f.read(limit + 1)
            assert f.status == 200 and len(raw) <= limit
            if not raw.startswith(b"%PDF"):
                raise ValueError("non-PDF")
            item.update(
                status=f.status,
                observed_url=f.url,
                sha256=digest(raw),
                size=len(raw),
                content_type=f.headers.get("Content-Type"),
                modified=f.headers.get("Last-Modified"),
            )
            dst.write_bytes(raw)
    except (OSError, ValueError) as e:
        item["failure"] = str(e)
        if isinstance(e, HTTPError):
            item["status"] = e.code
    receipt.write_text(json.dumps(item, indent=2) + "\n")
    print(item)


if __name__ == "__main__":
    choice = sys.argv[1]
    fetch(choice, PAPERS[choice])
