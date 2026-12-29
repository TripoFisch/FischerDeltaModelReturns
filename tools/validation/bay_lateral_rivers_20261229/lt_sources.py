"""Offline reading of Wark's river surveys from the earlier laboratory archive."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VAL = HERE.parent
OLD = VAL / "bay_compound_flume_20261229"
CACHE = Path(os.environ["SCR"])
SOURCE = "a7fc7e7cd7ff3fcd76f16193bdc86a4884175153830feb6503b149470a2fecf0"
SETUPS = {
    # Internal key, source title line, slope, number of height rows,
    # number of lines holding profile pairs. PDF pages are one-based.
    "BLK2": (483, 1, 6, 7, 7),
    "MAN6": (483, 28, 33, 14, 2),
    "MN14": (484, 16, 21, 11, 3),
    "OUSE": (485, 0, 5, 13, 8),
    "SEV2": (485, 34, 39, 36, 2),
    "SEV2B": (487, 0, 5, 36, 2),
    "TEES": (488, 4, 9, 5, 6),
    "TORR": (488, 28, 34, 15, 8),
    "TORRB": (489, 24, 30, 6, 8),
    "TRT3": (490, 8, 13, 26, 13),
}
AVERAGED = {"SEV2", "SEV2B", "TRT3"}
WEIR = {"BLK2", "TEES"}
MAIN = [k for k in SETUPS if k not in {"SEV2B", "TORRB"}]
G = 9.80665


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, data):
    (HERE / (name + ".json")).write_text(
        json.dumps(data, indent=1, allow_nan=False, default=lambda v: v.item()) + "\n"
    )


def source():
    item = json.loads((CACHE / "wark.receipt").read_bytes())
    assert item == read("source-wark", OLD) and item["sha256"] == SOURCE == digest(
        CACHE / "wark.bin"
    )
    return item


@dataclass(frozen=True)
class Site:
    key: str
    points: np.ndarray
    main: np.ndarray
    zones: np.ndarray
    extent: np.ndarray
    bank: float
    slope: float
    h: np.ndarray
    q: np.ndarray
    n: np.ndarray
    width_limits: np.ndarray
    source_hash: str

    def ranges(self, alternate=False):
        # The source identifies conveyance at the flood bank in Torridge
        # and Trent. A partial Ouse range is retained as a separate check.
        restrict = self.key in {"TORR", "TORRB", "TRT3"}
        if alternate and (restrict or self.key == "OUSE"):
            restrict = not restrict
        return self.width_limits if restrict else self.extent


@lru_cache
def archives():
    source()
    doc = PdfReader(CACHE / "wark.bin")
    assert len(doc.pages) == 558
    return {i: doc.pages[i - 1].extract_text().splitlines() for i in range(483, 492)}


def floating(rows):
    return np.asarray(list(map(float, " ".join(rows).split())))


@lru_cache
def site(k):
    book = archives()
    page, start, s, nq, nxy = SETUPS[k]
    text = book[page]
    code = k.removesuffix("B")
    assert text[start].strip()[1:-1] == code
    header = " ".join(text[start + 1 : s])
    assert f" 2 {nq}" in header
    rows = text[s:-1]
    if len(rows) < 8 + nxy + nq:
        rows = rows + book[page + 1][:-1]
    end = 6 + nxy + nq
    source_hash = sha256(("\n".join(rows[:end])).encode()).hexdigest()
    numbers = rows[0].split()
    if k == "SEV2B":
        # OCR misses the -4 exponent on the second copy of the same
        # section. The source scan on PDF page 487 gives 1.95E-4.
        assert numbers[0] == "1.95E^"
        numbers[0] = "1.95E-4"
    slope = float(numbers[0])
    count, x0, x1, z_top, crest, _ = floating([rows[2]])
    points = floating(rows[3 : 3 + nxy]).reshape(-1, 2)
    main = floating([rows[3 + nxy]])
    trim = floating([rows[4 + nxy]])
    num, a, b, c = floating([rows[5 + nxy]])
    assert num == 3 and a <= b < c and c == x1
    assert len(points) == int(count) and np.all(np.diff(points[:, 0]) > 0)
    assert points[0, 0] <= x0 < x1 == points[-1, 0]
    assert len(trim) == len(main) == 2 and main[0] < main[1] and trim[0] < trim[1]
    assert np.isclose(max(points[:, 1]), z_top)
    if k == "TRT3":
        # Scan A4.11 prints a stray dot before this discharge.
        assert rows[6 + nxy + 9].endswith(".387.616")
        rows[6 + nxy + 9] = rows[6 + nxy + 9].replace(".387.616", "387.616")
    table = floating(rows[6 + nxy : end]).reshape(-1, 5)
    assert len(table) == nq and (table[:, -1] > 0).all()
    assert (table[:, 0] > points[:, 1].min()).all() and (table[:, 0] <= z_top).all()
    n = table[:, 1:4]
    assert (n > 0).all()
    if a == x0:
        assert np.all(n[:, 0] > 1000)
    else:
        assert np.all(n[:, 0] < 0.2)
    assert np.all(n[:, 1:] < 0.2)
    return Site(
        k,
        points,
        main,
        np.array([a, b]),
        np.array([x0, x1]),
        crest,
        slope,
        table[:, 0],
        table[:, -1],
        n,
        trim,
        source_hash,
    )


def audit():
    meta = {"input": source(), "files": {}}
    for k in SETUPS:
        s = site(k)
        meta["files"][k] = {
            "paper_page": SETUPS[k][0],
            "sha256": s.source_hash,
            "n": len(s.h),
            "points": len(s.points),
            "levels": len(np.unique(s.h)),
            "below_or_at_bank": int(np.sum(s.h <= s.bank)),
            "averaged": k in AVERAGED,
            "weir": k in WEIR,
            "included": k in MAIN,
            "limited": bool(np.any(s.ranges() != s.extent)),
            "zone_aligned": bool(np.allclose(s.main, s.zones)),
        }
    a, b = site("SEV2"), site("SEV2B")
    for key in ("points", "main", "h", "q"):
        np.testing.assert_array_equal(getattr(a, key), getattr(b, key))
    a, b = site("TORR"), site("TORRB")
    np.testing.assert_array_equal(a.points, b.points)
    assert set(zip(b.h, b.q, strict=True)).issubset(set(zip(a.h, a.q, strict=True)))
    meta["sites"] = len(MAIN)
    meta["pairs"] = sum(len(site(k).h) for k in MAIN)
    meta["alternates"] = ["SEV2B", "TORRB"]
    save("sources", meta)
    print(meta["sites"], meta["pairs"])


if __name__ == "__main__":
    audit()
