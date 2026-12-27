"""Rebuild a de-identified inventory of Hudson/Raritan shore and boat interviews."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
BASE = "https://apps-st.fisheries.noaa.gov/st1/recreational/MRIP_Survey_Data/"
CODE, NAME, TSN = "8835020102", "STRIPED BASS", "167680"
PERIODS = dict(history=(2000, 2013), development=(2014, 2019), disruption=(2020, 2020), later=(2021, 2025))
SHORE = set("12345")
PEAK = {4, 5, 10, 11}
TRIP = "AREA GEAR HRSF TIME PRIM1 PRIM1_COMMON MODE_F CATCH F_BY_P SEP_FISH CNTRBTRS LEADER".split()
CATCH = "SP_CODE COMMON CLAIM_UNADJ HARVEST_UNADJ RELEASE_UNADJ TOT_CAT".split()


def receipts(folder):
    result = {}
    for line in (folder / "fetch.jsonl").read_bytes().splitlines():
        item = json.loads(line)
        name = item["name"]
        if name not in {"schema.xls", "public.html"} and not name.startswith("ps_"):
            continue
        assert name == Path(name).name and name not in result
        suffix = {"schema.xls": "MRIP_Survey_Variables_CAL2026.xls", "public.html": "CSV/"}.get(name, "CSV/" + name)
        assert item["url"] == BASE + suffix
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == item["sha256"]
        result[name] = {k: item[k] for k in ("url", "sha256", "retrieved", "modified")}
    return result


def archive(year):
    assert 2000 <= year <= 2025
    start = year // 5 * 5
    return "ps_" + (str(year) if year >= 2020 else f"{start}_{start + 4}") + "_csv.zip"


def source(z, year, wave, kind, eligible=None):
    name = f"{kind}_{year}{wave}.csv"
    assert z.namelist().count(name) == 1
    with z.open(name) as stream:
        rows = csv.reader(io.TextIOWrapper(stream, encoding="latin1", newline=""))
        header = next(rows)
        required = (TRIP if kind == "trip" else CATCH) + "KOD YEAR WAVE MONTH ST AREA_X ID_CODE".split()
        assert set(required) <= set(header)
        keep = {v: header.index(v) for v in required + ["IMP_REC", "TSN1", "HRS_DTD", "BOAT_HRS", "ADD_HRS"] if v in header}
        idx = keep["AREA"] if kind == "trip" else keep["ID_CODE"]
        for row in rows:
            if kind == "trip":
                if row[idx] != "D":
                    continue
            elif row[idx] not in eligible:
                continue
            item = {k: row[i].strip() for k, i in keep.items()}
            assert int(item["YEAR"]) == year and int(item["WAVE"]) == wave
            yield item


def interview_day(t):
    key = t["ID_CODE"]
    if len(key) != 16 or not key[5:13].isdigit():
        return None
    try:
        d = date(int(key[5:9]), int(key[9:11]), int(key[11:13]))
    except ValueError:
        return None
    if d.year != int(t["YEAR"]) or d.month != int(t["MONTH"]) or (d.month + 1) // 2 != int(t["WAVE"]):
        return None
    return d


def valid_hours(clock, duration):
    try:
        hh, mm = divmod(int(clock), 100)
        hours = float(duration)
    except ValueError:
        return False
    return 0 <= hh < 24 and 0 <= mm < 60 and 0 < hours <= 24 and 60 * hours <= hh * 60 + mm


def complete(t, boat):
    if not boat:
        try:
            return float(t.get("ADD_HRS") or "0") == 0
        except ValueError:
            return False
    durations = [t[k] for k in ("BOAT_HRS", "HRS_DTD") if t.get(k)]
    return bool(durations) and all(valid_hours(t["TIME"], x) and float(x) >= float(t["HRSF"]) for x in durations)


def reason(t, boat, initial=False):
    """First failed rule only. No forced non-detections from missing detail."""
    if t["ST"] not in {"34", "36"} or t["AREA_X"] != "5":
        return "other_region"
    if t["MODE_F"] not in ({"8"} if boat else SHORE) or t["GEAR"] != "1":
        return "other_mode_or_gear"
    if t["PRIM1"] != CODE:
        return "other_target"
    if t["PRIM1_COMMON"].upper() != NAME or t.get("TSN1") not in {TSN, None, ""}:
        return "taxon_uncertain"
    if t.get("IMP_REC") not in {None, "0", ""} or t["KOD"].lower() not in {"we", "wd"}:
        return "dummy_or_imputed"
    if interview_day(t) is None:
        return "date"
    if not valid_hours(t["TIME"], t["HRSF"]):
        return "duration"
    if not initial and not complete(t, boat):
        return "incomplete_or_inconsistent_duration"
    if (t["CATCH"], t["F_BY_P"]) not in {("1", "1"), ("2", "8")} or t["SEP_FISH"] != "8":
        return "shared_or_unknown"
    if t["LEADER"] != t["ID_CODE"] or t["CNTRBTRS"] not in {"1", "88"}:
        return "group_or_unknown"
    return None


def tally(t, rows):
    if not rows:
        return "no_detail"
    seen = set()
    bass = (0, 0, 0)
    seen_landings = False
    for r in rows:
        if any(t[k] != r[k] for k in ("ID_CODE", "MONTH", "ST", "AREA_X", "KOD")):
            return "inconsistent"
        if r.get("IMP_REC") not in {None, "0", ""}:
            return "imputed_catch"
        code = r["SP_CODE"]
        if code in seen:
            return "duplicate_species"
        seen.add(code)
        try:
            counts = tuple(float(r[k]) for k in ("CLAIM_UNADJ", "HARVEST_UNADJ", "RELEASE_UNADJ"))
            total = float(r["TOT_CAT"])
        except ValueError:
            return "missing_count"
        if not all(v.is_integer() and v >= 0 for v in counts) or not math.isclose(sum(counts), total):
            return "adjusted_or_partial"
        if (code == "" and (total or len(rows) != 1 or t["CATCH"] != "2")) or (code and not total):
            return "ambiguous_zero"
        if bool(code) != bool(r["COMMON"]) or (code == CODE) != (r["COMMON"].upper() == NAME):
            return "taxon_uncertain"
        if code == CODE:
            bass = tuple(int(v) for v in counts)
        seen_landings |= counts[0] > 0
    if seen_landings != (t["CATCH"] == "1"):
        return "catch_conflict"
    a, b1, b2 = bass
    return dict(trips=1, hours=float(t["HRSF"]), positive=int(sum(bass) > 0), no_fish=int(seen == {""}),
                observed_kept=a, reported_kept=b1, released=b2, kept_trips=int(a + b1 > 0),
                release_trips=int(b2 > 0))


def screen(z, year, wave, removed, boat, initial=False):
    candidates = {}
    duplicates = set()
    for t in source(z, year, wave, "trip"):
        why = reason(t, boat, initial)
        if why:
            removed[why] += 1
            continue
        key = t["ID_CODE"]
        if key in candidates:
            duplicates.add(key)
            removed["duplicate_trip"] += 1
        candidates[key] = t
    detail = defaultdict(list)
    for r in source(z, year, wave, "catch", candidates):
        detail[r["ID_CODE"]].append(r)
    for key, t in candidates.items():
        values = "duplicate_trip" if key in duplicates else tally(t, detail[key])
        if isinstance(values, str):
            removed[values] += 1
        else:
            yield interview_day(t), values


def capture(folder, boat, initial=False):
    checked = receipts(folder)
    years = {}
    for year in range(2000, 2026):
        name = archive(year)
        assert name in checked
        removed, daily = Counter(), defaultdict(Counter)
        with zipfile.ZipFile(folder / name) as z:
            for wave in range(1, 7):
                for d, values in screen(z, year, wave, removed, boat, initial):
                    daily[d].update(values)
        months = defaultdict(Counter)
        for d, values in sorted(daily.items()):
            g = months[str(d.month)]
            g.update(values)
            g["days"] += 1
            g["positive_days"] += int(values["positive"] > 0)
        years[str(year)] = dict(exclusions=dict(removed), months=dict(months))
    return dict(receipts=checked, years=years)


def check(years, boat):
    assert sorted(map(int, years)) == list(range(2000, 2026))
    periods = {}
    for name, (lo, hi) in PERIODS.items():
        summary = Counter()
        removed = Counter()
        for year in range(lo, hi + 1):
            annual = years[str(year)]
            removed.update(annual["exclusions"])
            summary["years"] += int(bool(annual["months"]))
            for month, stats in annual["months"].items():
                assert 0 < stats["days"] <= stats["trips"]
                assert 0 <= stats["positive_days"] <= min(stats["days"], stats["positive"])
                assert stats["positive"] + stats["no_fish"] <= stats["trips"]
                assert max(stats["kept_trips"], stats["release_trips"]) <= stats["positive"]
                assert stats["hours"] > 0
                summary.update(stats)
                summary["peak" if int(month) in PEAK else "off_peak"] += stats["trips"]
        sufficient = (name in {"development", "later"} and summary["years"] >= (5 if name == "development" else 3)
                      and summary["trips"] >= 100 and summary["positive"] >= 15
                      and min(summary["peak"], summary["off_peak"]) > 0)
        if boat:
            sufficient &= summary["positive_days"] >= 10 and min(summary["peak"], summary["off_peak"]) >= 20
        periods[name] = dict(totals=dict(summary), exclusions=dict(removed), qualified=sufficient)
    return periods


def save(name, data):
    path = HERE / name
    if path.exists():
        assert json.loads(path.read_bytes()) == data
    else:
        with path.open("xb") as out:
            out.write((json.dumps(data, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--boat", action="store_true")
    group.add_argument("--initial", action="store_true", help="Reproduce the initial shore screen before the completion check.")
    args = p.parse_args()
    prefix = "boat-" if args.boat else "initial-" if args.initial else ""
    if args.folder:
        save(prefix + "monthly.json", capture(args.folder, args.boat, args.initial))
    result = check(json.loads((HERE / (prefix + "monthly.json")).read_bytes())["years"], args.boat)
    save(prefix + "support.json", result)
    for k, g in result.items():
        print(k, g["qualified"], g["totals"], g["exclusions"])
