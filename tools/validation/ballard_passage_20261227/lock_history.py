"""Audit the public Ballard chart using only historical sockeye fields."""
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
YEARS = range(2010, 2026)
HISTORIC = re.compile(r'"(count_datetime|count_\d+year)"\s*:\s*("[^"]*"|[^,\s}]+)')
GOV = "https://wdfw.wa.gov/fishing/reports/counts/lake-washington"
CHART = "https://pssp-count.wdfw-fish.us/salmon_counts_ballard.json"


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    if path.exists():
        assert read(path) == data
    else:
        with path.open("xb") as out:
            out.write((json.dumps(data, indent=2, allow_nan=False)+"\n").encode())


def days(first, last):
    t = date.fromisoformat("2001-"+first)
    end = date.fromisoformat("2001-"+last)
    while t <= end:
        yield t.strftime("%m-%d")
        t += timedelta(days=1)


def records(chart):
    """Project the date and explicitly historical year fields. No live counts or averages."""
    assert re.findall(r'"(\w+)"\s*:\s*\{\s*"data"\s*:\s*\[', chart) == ["sockeye"]
    by_year = {str(y): {} for y in YEARS}
    day, seen = None, set()
    for field, token in HISTORIC.findall(chart):
        if field == "count_datetime":
            d = date.fromisoformat(json.loads(token))
            assert d.year == 2026 and d not in seen
            seen.add(d)
            day = d.strftime("%m-%d")
        else:
            year = 2026-int(field[6:-4])
            assert day and year in YEARS
            if token == "null":
                continue
            value = json.loads(token)
            target = by_year[str(year)]
            assert type(value) is int and value >= 0 and day not in target
            target[day] = value
    return by_year


def reconcile(annual, by_year):
    comparison, counts = {}, [0, 0]
    season = set(days("06-12", "07-31"))
    required = set(days("06-15", "07-28"))
    for y in YEARS:
        key = str(y)
        rec = by_year[key]
        total = annual[key]
        assert total > 0 and list(rec) == sorted(rec)
        assert any(a > b for a, b in zip(list(rec.values()), list(rec.values())[1:]))
        regular = sum(rec[t] for t in season & rec.keys())
        all_dates = sum(rec.values())
        tol = max(10, total*.01)
        missing = sorted(required - rec.keys())
        ok = not missing and abs(regular-total) <= tol
        counts[int(y >= 2020)] += int(ok)
        comparison[key] = dict(first=min(rec), last=max(rec), days=len(rec), expected=len(season),
                               zeros=sum(v == 0 for v in rec.values()), outside=all_dates-regular,
                               sum_dates=all_dates, sum_regular=regular, difference=regular-total,
                               all_dates_match=abs(all_dates-total) <= tol, annual=total,
                               missing=missing, gaps=sorted(season - rec.keys()),
                               label_in_chart=y >= 2017, eligible=ok)
    return dict(years=comparison, passed=counts[0] >= 6 and counts[1] >= 4, support=counts)


def extract(folder):
    refs = {}
    for row in map(json.loads, (folder/"fetch.jsonl").read_bytes().splitlines()):
        name = row["name"]
        assert name == Path(name).name and name not in refs
        assert sha256((folder/name).read_bytes()).hexdigest() == row["sha256"]
        refs[name] = row
    assert refs["index.html"]["url"] == GOV and refs["sockeye.json"]["url"] == CHART
    index = (folder/"index.html").read_text("utf8")
    settings = re.search('<script type="application/json".*?>(.+?)</script>', index)
    links = json.loads(settings[1])["wdfwSalmonChart"]
    assert links["data_url"] == CHART and links["chart_type"] == "ballard_locks"
    assert all(f'id="lw-{s}-counts"' in index for s in ("coho", "sockeye", "chinook"))
    assert 'id="sockeye-annual"' in index and 'id="chinook-annual"' not in index
    annual_table = index.split('id="sockeye-annual"')[1].split("</table>")[0]
    cells = re.findall(r"<tr><td>((?:19|20)\d\d)</td><td>([\d,]+)</td></tr>", annual_table)
    assert len({k for k, v in cells}) == len(cells)
    annual = {k: int(v.replace(",", "")) for k, v in cells if int(k) in YEARS}
    assert len(annual) == len(YEARS)
    labels = (folder/"labels4.js").read_text("utf8")
    assert refs["labels4.js"]["url"].split("?")[0].removeprefix("https://wdfw.wa.gov") in index
    mapping = re.findall(r"count_(\d+)year:curYear-(\d+)", labels)
    assert mapping == [(str(i), str(i)) for i in range(1, 10)]
    by_year = records((folder/"sockeye.json").read_text("utf8"))
    return dict(receipts=refs, chart_species="sockeye", labelled_offsets=[int(i) for i, _ in mapping],
                observations=by_year, **reconcile(annual, by_year))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    study = extract(parser.parse_args().folder)
    save(HERE/"counts.json", study)
    print(study["support"], study["passed"])
    for y, row in study["years"].items():
        print(y, row["sum_regular"], row["annual"], row["difference"], row["gaps"][:3], row["eligible"])
