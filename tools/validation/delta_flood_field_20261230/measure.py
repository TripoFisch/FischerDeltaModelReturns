"""Pin the CC BY 4.0 open measurements and documented flume geometry."""

import json
import logging
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

import numpy as np
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
INFO = "https://data.mendeley.com/public-api/datasets/64sy6w5vkz/files?folder_id=root&version=3"
ARTICLE = "https://opus.lib.uts.edu.au/bitstream/10453/169093/2/Downstream%20semi-circular%20obstacles%27%20influence%20on%20floods%20arising%20from%20the%20failure%20of%20dams%20with%20different%20levels%20of%20reservoir%20silting.pdf"
DOC = "https://data.mendeley.com/public-files/datasets/64sy6w5vkz/files/64c379c9-5cc1-41a0-9250-037ad8712af7/file_downloaded"
SOURCE = HERE.parents[2] / "crates/fdmr-math/src/shallow2d.rs"
LOC = (
    np.array(
        [
            0,
            76,
            102,
            127,
            137,
            142,
            147,
            152,
            157,
            167,
            177,
            187,
            242,
            247,
            252,
            257,
            262,
            352,
            452,
            552,
        ]
    )
    / 100.0
)
TIMES = np.array([0.04, 0.08, 0.12, 0.2, 0.3, 0.4, 0.6, 0.8, 1, 1.5, 2, 3, 4, 5, 6])
RADII = (0.045, 0.075, 0.0)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def save(name, results):
    path = HERE / name
    raw = (
        json.dumps(results, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    if path.exists():
        assert path.read_bytes() == raw, path
    else:
        with path.open("xb") as f:
            f.write(raw)


def retrieve(cache):
    assert cache.is_dir() and not cache.resolve().is_relative_to(HERE.parents[2])
    for name, url, maximum in [
        ("files.json", INFO, 300000),
        ("water.docx", DOC, 60000),
        ("apparatus.pdf", ARTICLE, 16000000),
    ]:
        target = cache / name
        if target.exists():
            continue
        req = Request(
            url,
            headers={
                "User-Agent": "Sturgeon hydrology experiments https://tripofisch.com/sturgeon/"
            },
        )
        with urlopen(req, timeout=25) as f:
            data = f.read(maximum)
        assert 0 < len(data) < maximum
        with target.open("xb") as f:
            f.write(data)


def records(cache):
    source = cache / "water.docx"
    paper = cache / "apparatus.pdf"
    catalog = json.loads((cache / "files.json").read_bytes())
    assert len(catalog) == 1
    assert (
        digest(source)
        == catalog[0]["content_details"]["sha256_hash"]
        == "3e1f1c2c55c52a6181f472a268e417c3b520613fc384c50471d073d640c20a1f"
    )
    assert (
        digest(paper)
        == "6350b9757ccb631d57854ee804f589e840b5df316f7050cd1fb25c1b09830671"
    )
    assert (
        digest(SOURCE)
        == "56b8b13896ddc5b40bf8c04afe7a7e73bbb8ba1b2eb50340e4116275023292ae"
    )
    with ZipFile(source) as doc:
        body = fromstring(doc.read("word/document.xml"))
    out = {}
    tables = body.findall(".//{*}tbl")
    assert len(tables) == len(RADII)
    for radius, table in zip(RADII, tables):
        data = [
            ["".join(c.itertext()).strip() for c in r.findall("{*}tc")]
            for r in table.findall("{*}tr")
        ]
        assert len(data) == 23 and all(len(row) == 16 for row in data[:2] + data[3:])
        assert np.allclose(np.array(data[0][1:], float) / 100, radius)
        assert np.allclose(np.array(data[1][1:], float), TIMES)
        vals = np.array(data[3:], float) / 100
        assert np.allclose(vals[:, 0], LOC) and np.all(np.isfinite(vals))
        assert np.all((vals[:, 1:] >= 0) & (vals[:, 1:] < 0.50))
        out[radius] = vals[:, 1:].T.copy()
    return out


def verify_paper(cache):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    p = PdfReader(cache / "apparatus.pdf")
    for page, phrases in [
        (4, ["0.3 m width", "6 m length", "1.52 m"]),
        (7, ["0.08 to 0.16 s", "0.045 and 0.075 m", "1 m after"]),
        (8, ["fifty frames per second", "5.52 m"]),
        (16, ["pressure outlet"]),
    ]:
        line = " ".join(p.pages[page - 1].extract_text().split())
        assert all(t in line for t in phrases), page
    src = {
        "measurements": DOC,
        "dataset": "10.17632/64sy6w5vkz.3",
        "license": "CC BY 4.0",
        "inventory": INFO,
        "experiment": ARTICLE,
        "code": str(SOURCE.relative_to(HERE.parents[2])),
        "sha256": {
            "apparatus.pdf": digest(cache / "apparatus.pdf"),
            "water.docx": digest(cache / "water.docx"),
            "shallow2d.rs": digest(SOURCE),
        },
    }
    save("sources.json", src)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    cache = Path(sys.argv[1])
    if sys.argv[2:] == ["fetch"]:
        retrieve(cache)
    data = records(cache)
    verify_paper(cache)
    for r, z in data.items():
        print(r, z.shape, z[0, [0, 7, 14]], z[:, 14], z[-1, -3:])
