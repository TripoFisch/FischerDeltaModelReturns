"""Recorded measurements only. The public record keeps provenance and aggregates."""

import json
from functools import lru_cache
from hashlib import sha256

import numpy as np
from pypdf import PdfReader

from flume_archives import document
from flume_sources import save

SOURCE = "a7fc7e7cd7ff3fcd76f16193bdc86a4884175153830feb6503b149470a2fecf0"
# PDF page numbers are one-based. Line numbers below are zero-based in the
# indexed text (pypdf 7.2.0). Stop is exclusive. Series 2 has a split last row.
ROWBLOCKS = {
    "A1": ((473, 6, 32),),
    "A2": ((473, 39, 49), (474, 0, 18)),
    "A3": ((474, 25, 47),),
    "A4": ((475, 5, 19),),
    "A5": ((475, 24, 32),),
    "A6": ((476, 5, 25),),
    "A7": ((476, 30, 48),),
    "A7B": ((477, 5, 9),),
    "A8": ((477, 14, 39),),
    "A9": ((478, 5, 15),),
    "A10": ((478, 20, 39),),
    "A11": ((479, 5, 21),),
    "A13": ((479, 26, 33),),
}
TOTAL = (26, 29, 22, 14, 8, 20, 18, 4, 25, 10, 19, 16, 7)
PRIMARY = ("A1", "A2", "A3", "A4", "A6", "A7", "A8", "A9", "A10", "A11")
ROUGH = ("A7", "A7B", "A9", "A11", "N1", "N2", "N5", "N6")
TRAIN = ("A4", "A2", "A7")
CHALLENGE = tuple(k for k in PRIMARY if k not in TRAIN)
MYERS = ("M-A", "M-F")
G = 9.80665
BED = 0.001029
LOW = 0.001021


@lru_cache
def pages():
    path, info = document("wark")
    assert info["sha256"] == SOURCE
    doc = PdfReader(path)
    assert len(doc.pages) == 558
    ids = [320, 331, *range(472, 480), 492, 493]
    return {j: doc.pages[j - 1].extract_text().splitlines() for j in ids}


def fingerprint(record):
    return sha256(
        json.dumps(record, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()


def read_archive(label):
    book = pages()
    if label in ROWBLOCKS:
        rows = []
        for page, lo, hi in ROWBLOCKS[label]:
            rows.extend(book[page][lo:hi])
        if label == "A2":
            # The OCR put the Series 3 heading between the date and data.
            assert book[474][19] == "Series 3"
            rows.append(book[474][18] + " " + book[474][20])
        assert len(rows) == TOTAL[list(ROWBLOCKS).index(label)]
        q = []
        dates = []
        for line in rows:
            date, h, v, s, _t = line.split()
            # The example key in the source appendix transposes these two
            # columns. The row values are stage in metres, then flow in m³/s.
            vals = [float(h), float(v), float(s) / 1000]
            assert (
                0.04 <= vals[0] <= 0.315
                and 0.01 < vals[1] < 1.3
                and 0.0008 < vals[2] < 0.0012
            )
            q.append(vals)
            dates.append(date)
        table = np.asarray(q)
        if label == "A13":
            assert np.all(table[:, 0] < 0.15)
        else:
            assert np.all(table[:, 0] > 0.15)
        return table, {
            "pages": sorted({k[0] for k in ROWBLOCKS[label]}),
            "rows": len(q),
            "dates": len(set(dates)) if label != "A7B" else None,
            "row_hash": fingerprint(rows),
        }
    assert label in MYERS
    page = 492 if label == "M-A" else 493
    n = 12 if page == 492 else 8
    lines = book[page]
    # The two appendices have a different number of title lines.
    shift = int(page == 493)
    rows = lines[14 - shift : 14 - shift + n]
    if page == 492:
        # Visual check against the scanned number on page A4.13. Its
        # last decimal digit was recognized as a separate letter I.
        assert rows[9].endswith("44.3 IE-3")
        rows[9] = rows[9].replace("44.3 IE-3", "44.31E-3")
    cols = np.array([list(map(float, line.split())) for line in rows])
    assert cols.shape == (n, 5) and (cols[:, 1:4] == 0.01).all()
    assert lines[6 - shift].startswith("1.906E-3")
    xy = np.array(
        list(map(float, (lines[9 - shift] + " " + lines[10 - shift]).split()))
    ).reshape(-1, 2)
    assert (np.diff(xy[:, 0]) > 0).all()
    assert xy[0, 0] == 0 and xy[-1, 0] == (1.63 if page == 492 else 1.259)
    data = np.column_stack([cols[:, 0], cols[:, 4], np.full(n, 0.001906)])
    assert np.all(
        (data[:, 0] > 0.05)
        & (data[:, 0] < 0.13)
        & (data[:, 1] > 0.015)
        & (data[:, 1] < 0.08)
    )
    return data, {
        "pages": [page],
        "rows": n,
        "row_hash": fingerprint(rows),
        "profile": xy.tolist(),
    }


@lru_cache
def measures(label):
    q, _info = read_archive(label)
    q.setflags(write=False)
    return q


def audit():
    book = pages()
    assert "SUSPICIOUS" in book[473][32] and "query" in book[475][32]
    out = {}
    for label in (*ROWBLOCKS, *MYERS):
        q, info = read_archive(label)
        if "profile" in info:
            profile = info.pop("profile")
            info["survey_vertices"] = len(profile)
            info["survey_hash"] = fingerprint(profile)
        s = np.argsort(q[:, 0])
        out[label] = {
            **info,
            "minimum": q.min(0).tolist(),
            "maximum": q.max(0).tolist(),
            "different_flows": len(np.unique(q[:, 1])),
            "downward_steps": int((np.diff(q[s, 1]) < 0).sum()),
            "depth_flow_correlation": np.corrcoef(q[:, 0], q[:, 1])[0, 1],
            "rows_with_second_column_deeper_than_0315_m": int((q[:, 1] > 0.315).sum()),
        }
        print(
            label, len(q), len(np.unique(q[:, 1])), q.min(0).round(5), q.max(0).round(5)
        )
    save("observations", out)
    print("primary", sum(out[k]["rows"] for k in PRIMARY))


if __name__ == "__main__":
    audit()
