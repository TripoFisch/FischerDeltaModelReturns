"""Resolve immutable public release files before the candidate days."""

from datetime import date
from urllib.parse import urljoin
import re
from field_sources import HERE, read, prior, CACHE, public
from cropseason import HOST, INDEX, page

PAGES = (12, 15, 16, 18, 19, 20, 22, 23)


def choose():
    selected = {
        k
        for table in (prior("retention")["dates"], read(HERE / "targets.json")["dates"])
        for k in table
        if k[:4] >= "2020" and k[5:7] == "05"
    }
    calendar = {}
    records = []
    for index in PAGES:
        _, receipt = page(index)
        records.append(receipt)
        body = (CACHE / ("progress-" + str(index) + ".html")).read_text()
        for link, ext, datestr in re.findall(
            'href="([^"]+/prog[0-9]{4}\\.(txt|pdf))"[^>]*>[^<]*<span[^>]*><time datetime="([0-9-]{10})T',
            body,
        ):
            if (
                datestr[:4] not in ("2020", "2021", "2022", "2023")
                or datestr[5:7] != "05"
            ):
                continue
            entry = calendar.setdefault(datestr, {})
            assert ext not in entry
            entry[ext] = urljoin(INDEX + str(index), link)
    matched = {}
    for d in sorted(selected):
        times = [
            k
            for k in calendar
            if 0 < (date.fromisoformat(d) - date.fromisoformat(k)).days <= 7
        ]
        if times:
            matched[d] = max(times)
        else:
            matched[d] = None
    return dict(
        catalog=records,
        match=matched,
        releases={k: calendar[k] for k in sorted({k for k in matched.values() if k})},
    )


def reports():
    info = choose()
    for issued, entry in info["releases"].items():
        docs = {}
        for ext in ("txt", "pdf"):
            url = entry[ext]
            assert "/sites/default/release-files/8336h188j/" in url
            docs[ext] = public(
                url, "rice-" + issued + "." + ext, 2000000, (HOST,), True
            )
        yield issued, docs


if __name__ == "__main__":
    print(choose()["match"], flush=True)
    for k, docs in reports():
        print(k, len(docs["txt"][0]), len(docs["pdf"][0]), flush=True)
