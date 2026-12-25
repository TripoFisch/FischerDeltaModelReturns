"""Independent diagnostic from the published USGS plot. Never a station input."""

import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from gates import read
from support import save

DIGEST = "27f8713c037cbdd48b99cc34a794efbef072d896ea6db0984d91496cdb85aa96"
URL = "https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43"


def extract(file):
    from pypdf import PdfReader

    assert hashlib.sha256(file.read_bytes()).hexdigest() == DIGEST
    page = PdfReader(file).pages[42]
    ops = page.get_contents().operations
    (x0, y0, width, height), rect = ops[5576]
    assert rect == b"re" and "01407081" in page.extract_text()
    (a, b, c, d, dx, dy), cm = ops[5594]
    assert cm == b"cm" and (a, b, c, d) == (1, 0, 0, 1)
    # Figure 18A. Oct 27 00:00 local through Nov 1 00:00 local.
    # -4 to 16 feet NAVD88. Each printed x may have several y values.
    byx = defaultdict(list)
    for (x, y), op in ops[5599:7407]:
        assert op in (b"m", b"l")
        byx[float(x + dx - x0) / float(width) * 120 * 60].append(
            (float(y + dy - y0) / float(height) * 20 - 4) * 0.3048
        )
    assert len(byx) == 562
    points = sorted((k, (min(q) + max(q)) / 2) for k, q in byx.items())
    return np.array(points).T


def compare(path):
    x, y = extract(path)
    a = read("momentum_turn_sandy_8")["sites"]["01407081"]["trace"]
    origin = datetime.fromisoformat("2012-10-27T00:00:00-04:00")
    start = (datetime.fromisoformat(a["first"]) - origin).total_seconds() / 60
    t = start + 6 * np.arange(len(a["observed"]))
    g = np.array(a["observed"], float)
    z = np.interp(t, x, y)
    peak = y.argmax()
    out = {
        "source": URL,
        "hash": DIGEST,
        "first": a["first"],
        "plotted_m": z.tolist(),
        "max_step_min": float(np.diff(x).max()),
        "plot_peak_m": y[peak],
        "plot_minutes_from_start": x[peak] - start,
        "n": int(np.isfinite(g).sum()),
        "overlap_rmse_m": float(np.sqrt(np.nanmean((g - z) ** 2))),
    }
    print({k: v for k, v in out.items() if k != "plotted_m"})
    save("figure18", out)


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
