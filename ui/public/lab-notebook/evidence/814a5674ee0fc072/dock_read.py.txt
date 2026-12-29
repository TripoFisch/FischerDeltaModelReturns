"""Digitize the plotted polylines, not symbols or legend keys. No figure is copied."""

from sherman import HERE, SCR
from pypdf import PdfReader
import hashlib, os, sys
import numpy as np, pandas as pd

PDF = SCR / "dock.pdf"
SHA = "32d56ceae7f34c5fa655c614cde2cc8c1a5c520a9b4698115f7468784dd45005"


def curves():
    assert hashlib.sha256(PDF.read_bytes()).hexdigest() == SHA
    a = PdfReader(PDF).pages[57].get_contents().operations
    p = np.zeros(2)
    stack = []
    paths = []
    for i, (v, op) in enumerate(a):
        if op == b"q":
            stack.append(p.copy())
        elif op == b"Q":
            p = stack.pop()
        elif op == b"cm":
            assert v[:4] == [1, 0, 0, 1]
            p += np.array(v[4:], float)
        elif op == b"m":
            pts = [p + np.array(v, float)]
        elif op == b"l":
            pts.append(p + np.array(v, float))
        elif op == b"S" and 6716 <= i < 34075:
            pts = np.array(pts)
            paths.append((i, pts))
    return paths


def sample():
    lines = curves()
    pts = dict(lines)
    x = np.array(
        [
            pts[i][0, 0]
            for i in [6809, 6759, 6763, 6767, 6771, 6775, 6789, 6793, 6800, 6804]
        ]
    )
    y = np.array([pts[i][0, 1] for i in [6841, 6722, 6726, 6730, 6734, 6748, 6755]])
    a = np.polyfit(x, 200 * np.arange(10), 1)
    b = np.polyfit(y, np.arange(-3, 4), 1)
    print(
        "Max axis residual",
        abs(np.polyval(a, x) - 200 * np.arange(10)).max(),
        abs(np.polyval(b, y) - np.arange(-3, 4)).max(),
    )

    def stars(lo, hi):
        pairs = [p[0] for i, p in lines if lo <= i <= hi]
        pack = np.array(pairs).reshape(-1, 6, 2)
        assert np.ptp(pack, axis=1).max() < 0.01
        return pack[:, 0, :]

    out = {}
    for label, path in [
        ("no", stars(23186, 34030)),
        ("yes", pts[8770]),
        ("paperNo", stars(13811, 15043)),
        ("paperYes", pts[6937]),
    ]:
        t = np.polyval(a, path[:, 0])
        q = np.polyval(b, path[:, 1])
        print(label, len(q), np.diff(t).min(), t[0], t[-1])
        assert np.all(np.diff(t) > 0)
        out[label] = (t, q)
    return out


if __name__ == "__main__":
    for k, (t, q) in sample().items():
        print(
            k,
            [
                round(float(np.trapezoid(f, t)), 2)
                for f in (q, np.maximum(q, 0), np.minimum(q, 0))
            ],
        )
