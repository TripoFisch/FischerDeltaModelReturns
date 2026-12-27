"""Rebuild the Buoy 10 sample inventory. Source reports remain outside the repo."""

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import argparse
import json
import math
import re


def write_or_check(path, data):
    if path.exists():
        assert json.loads(path.read_bytes()) == data, f"Changed results for {path}"
    else:
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(data, out, indent=2, allow_nan=False)
            out.write("\n")


def provenance(raw, names):
    info = {r["name"]: r for r in map(json.loads, (raw / "fetch.jsonl").read_bytes().splitlines())}
    records = {}
    for name in names:
        source = info[name]
        assert sha256((raw / name).read_bytes()).hexdigest() == source["sha256"]
        records[name] = {k: source[k] for k in ("url", "retrieved", "sha256", "modified")}
    return records


def fish_date(year, value):
    # Both states use Pacific calendar dates, one of two label orders.
    match = re.fullmatch(r"(\d+)-(Jul|Aug|Sep|Oct)", value)
    if match:
        day, month = match.groups()
    else:
        month, day = re.fullmatch(r"(Aug|Sept)\. (\d+)", value).groups()
    return date(year, {"Jul": 7, "Aug": 8, "Sep": 9, "Sept": 9, "Oct": 10}[month], int(day))


def classify(fields, duplicate):
    """Ignore mixed strata and reported closures even if the retained count is numeric."""
    _, boats, anglers, chinook, coho, text = fields
    comment = text.lower()
    if duplicate or "charter" in comment or "private boat" in comment:
        return "stratum"
    if "jetty" in comment:
        return "jetty"
    if "no sampl" in comment or "not sampled" in comment or "no effort" in comment:
        return "unsampled"
    if (
        "closed" in comment
        or "enforcement" in comment
        or "must be released" in comment
        or ("coho" in comment and "chinook" not in comment)
    ):
        return "restriction"
    if not all(re.fullmatch(r"\d+", x) for x in (anglers, chinook, coho)):
        return "missing_or_marked"
    if int(anglers) < 10:
        return "small_or_zero"
    return "included"


def washington(raw):
    from lxml import html

    page = html.fromstring((raw / "wa.html").read_bytes())
    data, counts = [], {}

    def label(tag):
        return " ".join(tag.text_content().split())

    for table in page.xpath("//table"):
        year = int(label(table.xpath("preceding::h2[1]|preceding::h3[1]|preceding::h4[1]")[-1]))
        if not 2010 <= year <= 2025:
            continue
        assert str(year) not in counts
        trs = table.xpath(".//tr")
        heading = "".join(label(trs[0]).lower().split())
        assert "anglerschinookkeptcohokept" in heading and "boats" in heading
        samples = defaultdict(list)
        repeat = 0
        previous = ""
        for tr in trs[1:]:
            cells = tr.xpath("./td|./th")
            fields = [label(c) for c in cells]
            if repeat:
                assert len(fields) == 5
                fields.insert(0, previous)
                repeat -= 1
            else:
                previous = fields[0]
                repeat = int(cells[0].get("rowspan", 1)) - 1
            assert len(fields) == 6
            samples[fish_date(year, fields[0])].append(fields)
        assert repeat == 0
        reasons = Counter()
        positive = 0
        for day, rows in samples.items():
            if len(rows) == 1 and all(v.isdigit() for v in rows[0][2:5]) and int(rows[0][2]) > 0:
                positive += 1
            if day.month != 8 or day.day > 21:
                continue
            fields = rows[0]
            reason = classify(fields, len(rows) != 1)
            reasons[reason] += 1
            if reason != "included":
                continue
            comment = fields[5].lower()
            data.append(
                dict(
                    day=day,
                    anglers=int(fields[2]),
                    chinook=int(fields[3]),
                    coho=int(fields[4]),
                    named=all(fish in comment for fish in ("chinook", "coho")),
                )
            )
        counts[str(year)] = dict(
            records=len(trs) - 1,
            dates=len(samples),
            positive_single_numeric=positive,
            aug1_21_missing=21 - sum(reasons.values()),
            aug1_21=dict(reasons),
        )
    assert set(counts) == set(map(str, range(2014, 2026)))
    return sorted(data, key=lambda r: r["day"]), counts


def oregon(raw):
    from pypdf import PdfReader

    counts, all_days = {}, []
    for year in (2023, 2024, 2025):
        reader = PdfReader(raw / f"B10_{year}.pdf")
        rows, excluded = {}, Counter()
        sample = year == 2024
        for page in reader.pages:
            text = page.extract_text().replace("‐", "-").replace(",", "")
            whole = "".join(text.lower().split())
            assert (
                "anglerssampled" in whole and "keptfishsampled" in whole
                if sample
                else "anglertrips" in whole and "estimatedretainedcatch" in whole
            )
            for line in text.splitlines():
                if not re.match(r"^\d+-(?:Aug|Sep)\b", line):
                    continue
                tokens = line.split()
                day = fish_date(year, tokens[0])
                assert day not in rows and len(tokens) == 14
                rows[day] = None
                boats, anglers, chinook, coho, steelhead, total = map(int, tokens[1:7])
                releases = list(map(int, tokens[11:]))
                if not anglers:
                    excluded["zero_effort"] += 1
                    continue
                assert min(boats, anglers, chinook, coho, steelhead, *releases) >= 0
                if total != chinook + coho + steelhead:
                    excluded["inconsistent_total"] += 1
                    continue
                rates = [x / anglers for x in (chinook, coho, steelhead, total)]
                if any(abs(v - float(tok)) > 0.005001 for v, tok in zip(rates, tokens[7:11], strict=True)):
                    excluded["rate_mismatch"] += 1
                    continue
                rows[day] = dict(
                    day=day,
                    anglers=anglers,
                    kept=chinook,
                    chinook=chinook + releases[0],
                    coho=coho + releases[1],
                )
        assert len(rows) == 61
        valid = [r for r in rows.values() if r]
        counts[str(year)] = dict(
            kind="sampled anglers" if sample else "estimated trips",
            reported=len(rows),
            positive=len(valid),
            excluded=dict(excluded),
            modified=reader.metadata.get("/ModDate"),
        )
        all_days.extend(valid)
    return sorted(all_days, key=lambda r: r["day"]), counts


def hourly(raw, filename):
    info = json.loads((raw / filename).read_bytes())
    if "error" in info:
        if not info["error"]["message"].startswith("No data was found"):
            raise ValueError(info["error"])
        return {}
    assert info["metadata"]["id"] == "9439040"
    records = {}
    for point in info["data"]:
        t = datetime.strptime(point["t"], "%Y-%m-%d %H:%M")
        if t.minute or not point["v"] or any(v != "0" for v in point["f"].split(",")):
            continue
        assert t not in records
        value = float(point["v"])
        assert math.isfinite(value)
        records[t] = value
    return records


def temperature(raw):
    # Pacific daylight time spans the whole July–August study in all these years.
    groups = defaultdict(list)
    files, evidence = [], {}
    for year in range(2014, 2026):
        files.append(f"{year}.json")
        values = hourly(raw, files[-1])
        stat = {"hourly": len(values)}
        if year >= 2023:
            native = {}
            for block in range(2):
                files.append(f"{year}-{block}.json")
                batch = hourly(raw, files[-1])
                assert not batch.keys() & native.keys()
                native.update(batch)
            shared = native.keys() & values.keys()
            stat.update(
                top_of_hour=len(native),
                common=len(shared),
                disagreements=sum(values[t] != native[t] for t in shared),
            )
            if not values:
                values = native
        for stamp, temp in values.items():
            groups[(stamp - timedelta(hours=7)).date()].append(temp)
        evidence[str(year)] = stat
    daily = {day: math.fsum(v) / len(v) for day, v in groups.items() if 18 <= len(v) <= 24}
    return daily, dict(receipts=provenance(raw, files), hours=evidence)


def inventory(raw):
    files = ["index.html", "wa.html", *(f"B10_{year}.pdf" for year in (2023, 2024, 2025))]
    return dict(receipts=provenance(raw, files), oregon=oregon(raw)[1], washington=washington(raw)[1])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    args = p.parse_args()
    study = inventory(args.raw)
    write_or_check(Path(__file__).with_name("inventory.json"), study)
    print("Oregon", study["oregon"])
    print("Washington dates", sum(r["dates"] for r in study["washington"].values()))
    print("Supported August dates", [r["aug1_21"].get("included", 0) for r in study["washington"].values()])
