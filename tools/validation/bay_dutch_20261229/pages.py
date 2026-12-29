"""Private reading aids. Keep the source and rendered pages out of the reports."""

import json
import re
import sys
from pathlib import Path

import pypdfium2 as pdf

from catalog import ROOT, digest


def volume(name):
    src = ROOT / (name + ".pdf")
    expected = json.loads(Path(name + "-receipt.json").read_bytes())["sha256"]
    assert digest(src.read_bytes()) == expected
    return pdf.PdfDocument(src)


def inventory(name):
    directory = ROOT / name
    directory.mkdir(exist_ok=True)
    with volume(name) as doc:
        for j in range(len(doc)):
            page = doc[j]
            layer = page.get_textpage()
            lines = layer.get_text_bounded().splitlines()
            (directory / f"p{j + 1}.txt").write_text("\n".join(lines) + "\n")
            layer.close()
            page.close()
        print(name, len(doc))


def image(name, number, scale):
    index = int(number)
    assert 0 < float(scale) <= 2.0
    with volume(name) as doc:
        page = doc[index - 1]
        print("page", index, "width, height", page.get_size())
        shot = page.render(scale=float(scale))
        shot.to_pil().convert("L").save(ROOT / name / f"p{index}.png", optimize=True)
        page.close()


def match(name, pattern):
    files = sorted((ROOT / name).glob("p*.txt"), key=lambda p: int(p.stem[1:]))
    exp = re.compile(pattern, re.IGNORECASE)
    for file in files:
        txt = re.sub(r"\s+", "", file.read_text())
        hits = list(exp.finditer(txt))[:2]
        if hits:
            print(
                file.stem,
                "|".join(txt[max(0, x.start() - 12) : x.end() + 26] for x in hits),
            )


if __name__ == "__main__":
    {"inventory": inventory, "image": image, "match": match}[sys.argv[1]](*sys.argv[2:])
