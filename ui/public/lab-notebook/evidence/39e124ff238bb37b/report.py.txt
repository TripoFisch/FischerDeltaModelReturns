"""Fetch individual PDF ranges into private scratch for text only, capped per document."""

import io
import re
import sys
from urllib.request import Request, urlopen
import pypdf
from papers import ROOT, paths


class Requests(io.RawIOBase):
    unit = 256 * 1024

    def __init__(self, url, size, base, allow):
        self.pos = 0
        self.name = base
        self.url = url
        self.size = size
        self.blocks = {}
        self.etag = None
        self.allow = allow

    def tell(self):
        return self.pos

    def readable(self):
        return True

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = offset + [0, self.pos, self.size][whence]
        assert self.pos >= 0
        return self.pos

    def block(self, i):
        if i not in self.blocks:
            a = i * self.unit
            b = min((i + 1) * self.unit, self.size) - 1
            p = ROOT / (self.name + f"-{i}.bin")
            if not p.exists() and self.allow:
                assert len(list(ROOT.glob(self.name + "-*.bin"))) < 66
                with urlopen(
                    Request(self.url, headers={"Range": f"bytes={a}-{b}"}), timeout=15
                ) as r:
                    assert (
                        r.status == 206
                        and r.headers["Content-Range"] == f"bytes {a}-{b}/{self.size}"
                    )
                    if self.etag is None:
                        self.etag = r.headers["ETag"]
                    assert r.headers["ETag"] == self.etag
                    raw = r.read(self.unit + 1)
                    assert len(raw) == b - a + 1
                    with p.open("xb") as f:
                        f.write(raw)
            raw = p.read_bytes()
            assert len(raw) == b - a + 1
            self.blocks[i] = raw
        return self.blocks[i]

    def read(self, n=-1):
        end = min(self.size, self.pos + n if n >= 0 else self.size)
        parts = []
        while self.pos < end:
            i, k = divmod(self.pos, self.unit)
            count = min(end - self.pos, self.unit - k)
            parts.append(self.block(i)[k : k + count])
            self.pos += count
        return b"".join(parts)


def pages(url, label, allow=False):
    size = {"Survey.pdf": 45989615, "Lidar_Project.pdf": 22668820}[label]
    fh = Requests(url, size, label, allow)
    doc = pypdf.PdfReader(fh)
    for index, page in enumerate(doc.pages):
        yield index + 1, page.extract_text(), len(fh.blocks)


if __name__ == "__main__":
    for url, label in paths():
        print(label, flush=True)
        try:
            for n, text, blocks in pages(url, label, "fetch" in sys.argv):
                if n <= 4 or re.search(
                    "Easting|checkpoint|[46][23][0-9]{4}", text, re.I
                ):
                    print(
                        n, len(text), blocks, " ".join(text.split())[:115], flush=True
                    )
                if n >= 100:
                    break
        except (AssertionError, ValueError, OSError) as e:
            print(type(e).__name__, getattr(e, "code", None), flush=True)
