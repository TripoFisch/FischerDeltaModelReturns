"""Locate evidence by PDF page and read a narrow selection privately."""

import base64
import io
import re
import sys

import pypdfium2 as pdf

from fc_fetch import ARCHIVE, digest

HASH = "4dec7699714c8474f955361c1c07ff7031ea9982bd46f3bb54da3b8252424844"


def open_archive():
    assert digest(ARCHIVE) == HASH
    return pdf.PdfDocument(str(ARCHIVE))


def page_text(doc, index):
    page = doc[index - 1]
    t = page.get_textpage()
    text = t.get_text_bounded()
    t.close()
    page.close()
    return text


def preview(doc, index, scale=1.7, crop=None):
    page = doc[index - 1]
    raster = page.render(scale=scale)
    im = raster.to_pil()
    if crop is not None:
        w, h = im.size
        im = im.crop(
            tuple(round(x * n) for x, n in zip(crop, (w, h, w, h), strict=True))
        )
    buf = io.BytesIO()
    im.convert("L").save(buf, format="JPEG", quality=84)
    print("!" + base64.b64encode(buf.getvalue()).decode("ascii") + "!")
    raster.close()
    page.close()


if __name__ == "__main__":
    doc = open_archive()
    if sys.argv[1] == "index":
        print(len(doc), "pages")
        for i in range(1, len(doc) + 1):
            s = page_text(doc, i)
            a = [
                t.strip()
                for t in s.splitlines()
                if re.search("table|experimental results", t, re.IGNORECASE)
            ]
            if i in (1, 7, 15, 20, 102):
                print(i, len(s))
            if a:
                print(i, str(a[0])[:66])
    elif sys.argv[1] == "preview":
        for page in sys.argv[2:]:
            preview(doc, int(page))
    doc.close()
