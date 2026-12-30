"""Inspect the public supplementary workbook as XML, without evaluating formulas."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

from inventory import digest, keep

URL = "https://www.hydroshare.org/resource/c9a7e238c1484b439dba619aa3169bed/"


def get(folder, name, rel, online):
    url = URL + rel
    target = folder / name
    if online and not target.exists():
        req = Request(
            url,
            headers={
                "User-Agent": "Sturgeon drainage records https://tripofisch.com/sturgeon/"
            },
        )
        with urlopen(req, timeout=35) as f:
            data = f.read(9000000)
        assert len(data) < 9000000
        with target.open("xb") as stream:
            stream.write(data)
    return target


def sheets(folder, online=False):
    loc = "Lateral_C_Paper_Data.xlsx"
    catalogue = get(folder, "hs.xml", "data/resourcemap.xml", online)
    assert loc.encode() in catalogue.read_bytes()
    raw = get(folder, loc, "data/contents/" + loc, online)
    out = {
        "catalog_sha256": digest(catalogue),
        "book_sha256": digest(raw),
        "source": URL,
        "contents": [],
    }
    with ZipFile(raw) as z:
        assert sum(i.file_size for i in z.infolist()) < 150000000
        book = ET.fromstring(z.read("xl/workbook.xml"))
        strings = [
            "".join(v.itertext()) for v in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        for i, s in enumerate(book.find("{*}sheets"), 1):
            labels = []
            with z.open("xl/worksheets/sheet" + str(i) + ".xml") as f:
                for _, el in ET.iterparse(f, events=("end",)):
                    if el.tag.endswith("}row"):
                        if int(el.attrib["r"]) > 5:
                            break
                        for cell in el:
                            val = cell.find("{*}v")
                            if cell.attrib.get("t") == "s" and val is not None:
                                txt = strings[int(val.text)].strip()
                                if txt and txt not in labels:
                                    labels.append(txt)
            print(i, s.attrib["name"], labels[:20])
            out["contents"].append(s.attrib["name"])
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    folder = Path(sys.argv[1])
    assert folder.is_dir() and not folder.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    keep("workbook.json", sheets(folder, sys.argv[2:] == ["fetch"]))
