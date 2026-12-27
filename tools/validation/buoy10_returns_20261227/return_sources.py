"""Preseason Columbia fall Chinook stock forecasts, never dam counts or catches."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
YEARS = range(2014, 2027)
PAGES = {2018: 95, 2019: 12, 2020: 10, 2021: 10, 2022: 1, 2023: 1, 2024: 2, 2025: 4, 2026: 4}
CODES = ("LRH", "LRW", "LRB", "BPH", "URB", "PUB", "SAB")
# February estimates in the pre-North of Falcon planning tables. No double
# counting Snake River wild, which belongs to upriver bright.
EXPECTED = (365600, 340400, 431000, 580800, 484900, 547400, 547800, 718000, 651300)
# Manually verified from the image in the 2025 PDF on p4.
IMAGE_VALUES = (121500, 14200, 4300, 184700, 313400, 79000, 900)


def read(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    if path.exists():
        assert read(path) == obj, path.name
    else:
        with path.open("x", encoding="utf8", newline="\n") as f:
            json.dump(obj, f, indent=2, allow_nan=False)
            f.write("\n")


def receipt(raw):
    rows = [json.loads(s) for s in (raw/"fetch.jsonl").read_bytes().splitlines()]
    assert len({t["name"] for t in rows}) == len(rows)
    for t in rows:
        assert Path(t["name"]).name == t["name"] and t["url"].startswith("https://")
        assert sha256((raw/t["name"]).read_bytes()).hexdigest() == t["sha256"]
    return {t["name"]: t for t in rows}


def council(path, y):
    from pypdf import PdfReader

    pdf = PdfReader(path)
    cover = " ".join(pdf.pages[0].extract_text().upper().split())
    month = re.search(r"(FEBRUARY|MARCH) "+str(y), cover)
    assert month and "PRESEASON REPORT I" in cover
    pages = {i+1: p.extract_text() for i, p in enumerate(pdf.pages[:55])}
    i, = [i for i, t in pages.items() if i <= 20 and "LRW Fall" in t]
    t = pages[i]
    assert "preseasonadultchinooksalmonstockforecastsinthousandsoffish" in "".join(t.lower().split())
    assert "ColumbiaRiver(OceanEscapement)" in "".join(t.split())
    assert re.search(str(y)+r"\s+Methodology for "+str(y), t)
    items = re.findall(r"^\s*([A-Z]{3}) Fall .+?(\d+\.\d+)\s*$", t, re.MULTILINE)
    assert Counter(k for k, _ in items) == Counter(("URB", "LRW", "LRH", "SCH", "MCB"))
    primary = {k: round(float(x)*1000) for k, x in items}
    stocks, = [j for j, r in pages.items() if "five major fall stock" in " ".join(r.split())]
    assert any("select area bright" in " ".join(pages[j].lower().split()) for j in (stocks, stocks+1))
    second = [j for j, r in pages.items() if j > 35 and "Columbia River adult" in r]
    assert len(second) == 3
    # In chapter II the first five blocks are fall, the sixth is summer.
    control = [round(float(x)*1000) for j in second for x in re.findall(
        r"^\s*"+str(y)+r"(?:c/)?\s+(\d+\.\d+)\s+-", pages[j], re.MULTILINE)]
    assert len(control) == 6
    discord = {k: x for k, x in zip(("URB", "LRW", "LRH", "SCH", "MCB"), control[:5], strict=True)
               if x != primary[k]}
    return dict(file=path.name, cover=month.group(0), created=pdf.metadata["/CreationDate"][2:10],
                modified=pdf.metadata["/ModDate"][2:10], amended_late="AMENDED APRIL 2024" in cover,
                table_page=i, five_major_groups=primary, definition_page=stocks,
                comparison_pages=second, chapter_II_differences=discord, all_stocks=False)


def state(raw, y):
    from pypdf import PdfReader

    name = f"wa{y}" + ("b" if y in (2019, 2020, 2022, 2023) else "") + ".pdf"
    pdf = PdfReader(raw/name)
    stamp = pdf.metadata["/CreationDate"][2:10]
    pg = pdf.pages[PAGES[y]-1]
    t = pg.extract_text()
    assert "fall chinook" in " ".join(t.lower().split()) and "forecast" in t.lower()
    assert str(y) in t
    if y == 2025:
        assert sha256(pg.images[0].data).hexdigest() == "34bdf304eb5a2998b6b79927273bda11be849818a6a290f42eba20873b46babb"
        parts = dict(zip(CODES, IMAGE_VALUES, strict=True))
        total = 718000
    else:
        parts = {}
        for code in CODES:
            line, = [s for s in t.splitlines() if re.search(r"\b"+code+r"\b", s) and
                     re.search(r"(?:\d+,)?\d{3}\d?\s*$", s)]
            tail = line.split()[-1]
            if y == 2018 and code == "LRB":
                assert tail == "3,7003"  # trailing superscript footnote 3
                tail = tail[:-1]
            parts[code] = int(tail.replace(",", ""))
        line, = [s for s in t.splitlines() if s.strip().startswith("Columbia River Total")]
        total = int(line.split()[-1].replace(",", ""))
    assert total == sum(parts.values()) == EXPECTED[y-2018]
    return dict(file=name, page=PAGES[y], created=stamp, reported=total, groups=parts,
                transcription="image" if y == 2025 else "text")


def verify(data):
    assert set(data["council"]) == {str(y) for y in YEARS}
    assert set(data["early_plans"]) == {str(y) for y in PAGES}
    for key, row in data["early_plans"].items():
        assert key+"0101" <= row["created"] <= key+"0630"
        assert set(row["groups"]) == set(CODES)
        assert sum(row["groups"].values()) == row["reported"] == EXPECTED[int(key)-2018]
        assert row["file"] in data["sources"]
    assert all(date[4:6] in ("07", "09") for date in data["joint_report_covers"].values())
    assert all(not v["all_stocks"] for v in data["council"].values())
    assert all(v > 0 for v in data["eligible_dates"].values())
    assert data["missing_training"] == ["2014", "2015", "2016", "2017"]
    assert not data["passed"]


def inventory(raw):
    from pypdf import PdfReader

    sources = receipt(raw)
    covers = {}
    for y in range(2014, 2026):
        page = PdfReader(raw/f"or{y}.pdf").pages[0].extract_text()
        month, day = re.search(r"(July|September)\s+(\d{1,2}),?\s+"+str(y), page).groups()
        covers[str(y)] = f"{y}{7 if month == 'July' else 9:02}{int(day):02}"
    early = {str(y): state(raw, y) for y in PAGES}
    preliminary = {str(y): council(raw/f"{y}.pdf", y) for y in YEARS}
    later = {}
    for y, stamp, label, total in ((2020, "20200518", b"May 18, 2020", 420400),
                                    (2025, "20250603", b"June 3, 2025", 736200)):
        name = f"or{y}.html"
        page = (raw/name).read_bytes()
        assert label in page and f"{total:,}".encode() in page
        later[str(y)] = dict(file=name, announcement=stamp, forecast=total,
                             difference=total-early[str(y)]["reported"])
    history = read(HERE.parent/"buoy10_20261227/inventory.json")["washington"]
    eligible = {str(y): history[str(y)]["aug1_21"]["included"] for y in range(2014, 2026)}
    eligible["2026"] = read(HERE.parent/"buoy10_confirmation_20261227/results.json")["years"]["2026"]["washington"]["dates"]
    missing = [str(y) for y in range(2014, 2020) if str(y) not in early]
    return dict(sources=sources, council=preliminary, joint_report_covers=covers,
                early_plans=early, spring_updates=later, eligible_dates=eligible,
                missing_training=missing, passed=not missing and len(early) >= 11)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", nargs="?", type=Path)
    source = parser.parse_args().raw
    path = HERE/"support.json"
    data = inventory(source) if source else read(path)
    verify(data)
    save(path, data)
    print("Missing earlier plans", data["missing_training"], "eligible", data["passed"])
    print([(k, v["chapter_II_differences"]) for k, v in data["council"].items() if v["chapter_II_differences"]])
