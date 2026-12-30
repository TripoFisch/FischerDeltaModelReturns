"""Pair public government text and PDF tables by release, heading, units and state."""

from datetime import date, timedelta
import re
from io import BytesIO
from pypdf import PdfReader
from field_sources import emit
from releasetimes import choose, reports


def values(text, name, week):
    heading = "Rice " + name + " - Selected States"
    assert heading in text
    body = text.split(heading, 1)[1]
    part = body.split("California", 1)[0]
    stamp = week.strftime("%B ") + str(week.day) + ","
    assert part.count(stamp) >= 2 and "percent" in part.lower() and "Arkansas" in part
    assert (
        f"{week.year - 5}-{week.year - 1}" in part and part.count(str(week.year)) >= 2
    )
    row = body.split("California", 1)[1].split("Louisiana", 1)[0]
    cols = re.findall(r"[0-9]+|-", row)
    assert len(cols) == 4
    if "-" in cols:
        assert "Represents zero" in text
    data = [int(v) if v != "-" else 0 for v in cols]
    assert all(0 <= i <= 100 for i in data)
    return data


def run():
    result = choose()
    for stamp, docs in reports():
        day = date.fromisoformat(stamp)
        assert day.weekday() == 0
        week = day - timedelta(days=1)
        content = docs["txt"][0].decode("latin1")
        text = " ".join(content.split())
        released = day.strftime("Released %B ") + str(day.day) + ", " + str(day.year)
        assert released in text
        doc = PdfReader(BytesIO(docs["pdf"][0]))
        lines = []
        page = {}
        for i, item in enumerate(doc.pages):
            extracted = " ".join(item.extract_text(extraction_mode="layout").split())
            lines.append(extracted)
            for name in ("Planted", "Emerged"):
                if "Rice " + name + " - Selected States" in extracted:
                    page[name] = i + 1
            if len(page) == 2:
                break
        combined = " ".join(lines)
        evidence = {}
        for name in ("Planted", "Emerged"):
            n = values(text, name, week)
            assert values(combined, name, week) == n
            evidence[name] = dict(
                prior_year=n[0],
                prior_week=n[1],
                current=n[2],
                average=n[3],
                pdf_page=page[name],
            )
        result["releases"][stamp] = dict(
            sources={k: r[1] for k, r in docs.items()}, week=str(week), rows=evidence
        )
    for key, stamp in result["match"].items():
        if stamp:
            assert stamp < key
    return result


if __name__ == "__main__":
    out = run()
    for k, v in out["releases"].items():
        print(k, v["rows"]["Planted"]["current"], v["rows"]["Emerged"]["current"])
    emit(out, "planting")
