"""Convert the two halves of the Twitchell weekly meter table with explicit date handling."""

import itertools
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from inventory import digest, keep
from pypdf import PdfReader

AF = 43560 * 0.3048**3
DAY = 86400


@dataclass(frozen=True)
class Window:
    start: date
    finish: date
    east: float
    west: float

    @property
    def days(self):
        return (self.finish - self.start).days

    @property
    def total(self):
        return self.east + self.west


def read(source):
    report = source / "usgs.pdf"
    assert (
        digest(report)
        == "0ebdcfe38771e6ed13ffb2437f60283286269d534e3850400b582eb87678d2ce"
    )
    doc = PdfReader(report)

    def page(n):
        return " ".join(doc.pages[n - 1].extract_text().split())

    assert "less than 2 percent" in page(7)
    table = page(10)
    assert "January 8,1996" in table
    halves = table.split("Date meter was read ")
    assert len(halves) == 3
    raw = []
    for i, s in enumerate(halves[1:]):
        dates, body = s.split(" East pump ")
        east, body = body.split(" West pump ")
        west, total = body.split(" Total ")
        dates = dates.removesuffix(" Total").split()
        if i:
            total = total.split(" Because of differences")[0]
        cols = [c.split() for c in (east, west, total)]
        assert all(len(c) == len(dates) + i for c in cols)
        if i:
            printed = [float(c.pop().replace(",", "")) for c in cols]
        for label, values in zip(dates, zip(*cols)):
            t = datetime.strptime(label, "%m/%d/%y").date()
            if "NR" in values:
                assert values == ("NR",) * 3
                raw.append((t, None))
            else:
                reading = tuple(float(v.replace(",", "")) for v in values)
                assert min(reading) >= 0
                raw.append((t, reading))
    assert raw[-1][0] == date(1995, 1, 8) and raw[-2][0] == date(1995, 12, 18)
    # The ambiguous printed terminal date belongs only to the total audit.
    assert all(b[0] > a[0] for a, b in itertools.pairwise(raw[:-1]))
    segments = []
    new = []
    prev = None
    faults = []
    for t, observed in raw[:-1]:
        if observed is None:
            continue
        e, w, total = observed
        if abs(e + w - total) > 0.011:
            faults.append(t.isoformat())
            if new:
                segments.append(new)
            new = []
        elif prev is not None:
            new.append(Window(prev, t, e * AF, w * AF))
        prev = t
    if new:
        segments.append(new)
    values = [q for _, q in raw if q is not None]
    monthly = page(11)
    assert "11,232 14,652 1,333 15,985" in monthly
    assert "3,420" in monthly
    audit = {
        "source_sha256": digest(report),
        "raw_rows": len(raw),
        "missing": sum(q is None for _, q in raw),
        "date_conflict": raw[-1][0].isoformat(),
        "failed_component_days": faults,
        "printed_weekly_af": printed,
        "computed_weekly_af": [round(sum(q[i] for q in values), 2) for i in range(3)],
        "monthly_total_aug94_dec95_af": 14652,
        "monthly_total_add_jan96_af": 15985,
        "dropped_unsupported_first_and_last_af": [raw[0][1][2], raw[-1][1][2]],
        "intervals": sum(map(len, segments)),
        "span_days": sum(w.days for seg in segments for w in seg),
        "spans": sorted({w.days for seg in segments for w in seg}),
    }
    return segments, audit


def regular(segments):
    out = []
    for part in segments:
        keepers = []
        for w in part:
            if 5 <= w.days <= 9:
                keepers.append(w)
            elif keepers:
                out.append(keepers)
                keepers = []
        if keepers:
            out.append(keepers)
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    segments, a = read(Path(sys.argv[1]))
    print(a, [len(s) for s in segments], [len(s) for s in regular(segments)])
    keep("meters.json", a)
