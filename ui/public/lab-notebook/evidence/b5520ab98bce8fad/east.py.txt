"""Check published field averages and daily support without interpolating data."""

import logging
import re
import sys
from pathlib import Path

from east_source import URL
from measure import digest, save
from pypdf import PdfReader


def check(cache):
    path = cache / "east.pdf"
    sha = digest(path)
    print(sha)
    assert sha == "ee6b089b8dc1caa811be11e9dffc05267fb921e0dc68673cde172418f9607f54"
    doc = PdfReader(path)

    def page(i):
        return " ".join(doc.pages[i - 1].extract_text().split())

    assert "260,487" in page(17)
    assert "cannot be directly measured" in page(24)
    raw = " ".join(page(i) for i in (48, 49, 50))
    assert "Mean* 0.47 -0.21 0.01 0.26" in raw
    assert "10/03/00 0.74 -0.01 0.03 0.68" in raw
    records = re.findall(
        r"(\d\d/\d\d/\d\d) (-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+)", raw
    )
    bad = {}
    for date, *data in records:
        a, b, c, d = map(float, data)
        mismatch = round(a + b + c - d, 3)
        if abs(mismatch) > 0.02:
            bad[date] = mismatch
    assert bad["10/03/00"] == 0.08
    inflow, outflow, storage, seep = 0.47, -0.21, 0.01, 0.26
    net = round(inflow + outflow, 2)
    assert abs(net + storage - seep) <= 0.02

    def scale(cfs):
        q = cfs * 0.3048**3
        return {
            "cfs": cfs,
            "m3_s": q,
            "m3_day": q * 86400,
            "mm_day": q * 86400000 / (260487 * 0.3048**2),
        }

    return {
        "source": URL,
        "sha256": sha,
        "source_pdf_pages": [17, 24, 48, 49, 50],
        "area_sqft": 260487,
        "water_year": 2001,
        "full_numeric_rows_extracted": len(records),
        "rounding_bound_cfs": 0.02,
        "signed_sum_minus_seepage_outside_rounding_cfs": bad,
        "screened_means": {
            "inflow": scale(inflow),
            "outflow": scale(outflow),
            "net_surface": scale(net),
            "table_storage_term": scale(storage),
            "residual_seepage": scale(seep),
        },
        "decision": "Withhold daily and lag tests. Numeric presence does not prove complete hourly coverage. Seepage is a balance residual.",
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    logging.disable(logging.WARNING)
    save("east.json", check(Path(sys.argv[1])))
