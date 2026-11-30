"""Import CDFW's San Francisco Bay Study catch matrices (#183;
ref:cdfw_baystudy): every midwater (MWT) and otter trawl (OT) tow,
1980-2025, with its catch by species and age class and the water it was
made in. The midwater trawl's sheet has the surface and the column's
average temperature and salinity; the otter trawl's, the bottom's. So
together they give the surface and the bed (#184).

Read from the two .xlsx matrices (openpyxl, values only). The Access
database holds the same tows; the matrices are used because they need no
driver. The stations' positions are not in the matrices: they are taken from
LTMRdata's Bay Study table (ltmr.py's ltmr_samples.csv.gz in the same output
folder, if it is there). The tows' clock times are taken as Pacific local
time (the matrices do not say; LTMRdata reads them so).

usage:  python -I baystudy.py [--data DIR] [--out DIR]
writes  <out>/baystudy_tows.csv.gz   one row per tow
        <out>/baystudy_catch.csv.gz  the tidy table for the rules' species: one row
                                     per tow, species and age class with any catch
                                     ("all ages" is the matrix's total column)
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

SOURCE = "cdfw-bay-study"
FOLDER = Path("cdfw-bay-study") / "unzipped" / "Bay Study Fish Matrices 1980-2025"
FILES = {"MWT": "BayStudy_MWT_1980-2025_FishMatrix.xlsx", "OT": "BayStudy_OT_1980-2025_FishMatrix.xlsx"}
PACIFIC = ZoneInfo("America/Los_Angeles")
TOW_COLUMNS = ["sample_id", "net", "date", "time_local", "time_utc", "station", "bay", "lon", "lat", "area", "reach",
               "depth_m", "survey_complete", "temperature_c", "salinity_psu", "temperature_avg_c", "salinity_avg_psu",
               "temperature_bottom_c", "salinity_bottom_psu", "tow_volume_m3", "tow_area_m2", "source"]
WATER = {"TempSurf": "temperature_c", "SalinSurf": "salinity_psu", "TempAvg": "temperature_avg_c",
         "SalinAvg": "salinity_avg_psu", "TempBott": "temperature_bottom_c", "SalinBott": "salinity_bottom_psu",
         "TowVolume": "tow_volume_m3", "TowArea": "tow_area_m2", "Depth": "depth_m"}
STAGES = {"": "all ages", "_Age0": "age-0", "_Age1": "age-1", "_Age1+": "age-1+", "_Age2+": "age-2+"}
CODES = {v["baystudy"]: k for k, v in fish.SPECIES.items()}


def _num(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def stations(out: Path) -> dict[str, tuple[float, float]]:
    """The Bay Study's stations' positions, from LTMRdata's table if imported."""
    p = out / "ltmr_samples.csv.gz"
    if not p.exists():
        return {}
    pos = {}
    for r in fish.read_csv(p):
        if r["survey"] == "Baystudy" and r["lon"] and r["lat"]:
            pos.setdefault(r["station"], (float(r["lon"]), float(r["lat"])))
    return pos


def species_columns(head: list) -> dict[int, tuple[str, str]]:
    """{column index: (species, life stage)} for the rules' species."""
    out = {}
    for i, h in enumerate(head):
        name = str(h or "").strip()
        for code, sp in CODES.items():
            if name.startswith(code) and name[len(code):] in STAGES:
                out[i] = (sp, STAGES[name[len(code):]])
    return out


def sheet_rows(path: Path):
    """The rows of the workbook's catch matrix: the sheet that is neither the
    metadata nor the species codes (named MWT_Catch_Matrix in one, 1980-2025 in the other)."""
    import openpyxl  # optional: tools/requirements.txt

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        name = next(n for n in wb.sheetnames if not any(w in n.lower() for w in ("metadata", "codes")))
        yield from wb[name].iter_rows(values_only=True)
    finally:
        wb.close()


def tows(net: str, rows, places: fish.Places, pos: dict, bays: dict) -> tuple[list[dict], list[dict]]:
    it = iter(rows)
    head = [str(h).strip() if h is not None else "" for h in next(it)]
    ix = {h: i for i, h in enumerate(head)}
    spc = species_columns(head)
    out_t, out_c = [], []
    for r in it:
        if r is None or r[ix["Date"]] is None:
            continue
        d = r[ix["Date"]]
        day = d.date() if isinstance(d, dt.datetime) else d
        tm = r[ix["Time"]] if "Time" in ix else None
        station = str(r[ix["Station"]]).strip()
        sid = f"{net}:{day.isoformat()}:{station}:{r[ix['Tow']] if 'Tow' in ix else 1}"
        t_local = t_utc = ""
        if isinstance(tm, dt.time):
            local = dt.datetime.combine(day, tm).replace(tzinfo=PACIFIC)
            t_local, t_utc = local.strftime("%H:%M"), local.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        lon, lat = pos.get(station, (None, None))
        bay = r[ix["Bay"]] if "Bay" in ix else None
        b = bays.get(str(int(bay))) if isinstance(bay, (int, float)) else None
        area, reach = places.of(lon, lat) if lon is not None else ("", "")
        if b:  # the survey's own embayment code names the area where the station's position does not
            area, reach = area or b["area"], reach or b["reach"]
        row = {"sample_id": sid, "net": net, "date": day.isoformat(), "time_local": t_local, "time_utc": t_utc,
               "station": station, "bay": bay, "lon": lon, "lat": lat, "area": area, "reach": reach,
               "survey_complete": r[ix["SurveyComplete"]] if "SurveyComplete" in ix else "", "source": SOURCE}
        for col, key in WATER.items():
            row[key] = _num(r[ix[col]]) if col in ix else None
        out_t.append(row)
        for i, (sp, stage) in spc.items():
            n = _num(r[i])
            if n and n > 0:
                out_c.append({"date": row["date"], "place": f"{net}:{station}", "area": area, "reach": reach, "species": sp,
                              "life_stage": stage, "measure": "catch", "value": n, "units": "fish per tow",
                              "source": f"{SOURCE}:{net}", "sample_id": sid})
    return out_t, out_c


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    d, o = fish.data_dir(a.data) / FOLDER, fish.out_dir(a.out)
    places, pos, bays = fish.Places(), stations(o), fish.areas_config()["baystudy_bays"]
    if not pos:
        print("no station positions (run ltmr.py first into the same --out): areas from the survey's bay codes only")
    all_t, all_c = [], []
    for net, f in FILES.items():
        t, c = tows(net, sheet_rows(d / f), places, pos, bays)
        days = sorted(x["date"] for x in t)
        print(f"{net}: {len(t)} tows, {len(c)} catch rows, {days[0]} to {days[-1]}")
        all_t += t
        all_c += c
    n1 = fish.write_csv(o / "baystudy_tows.csv.gz", all_t, TOW_COLUMNS)
    n2 = fish.write_csv(o / "baystudy_catch.csv.gz", all_c, fish.COLUMNS + ["sample_id"])
    print(f"wrote {o / 'baystudy_tows.csv.gz'} ({n1} tows) and {o / 'baystudy_catch.csv.gz'} ({n2} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
