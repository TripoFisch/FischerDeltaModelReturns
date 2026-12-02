"""#170: the 1977 Dutch Slough barrier's inputs and observations, fetched
and written as the experiment's own tables
(regions/sf-bay-delta/experiments/dutch-slough-barrier-1977/).

No DSM2 input set reaches 1977 (DWR's historical sets begin in 1990), so the
run is forced as the live cycle forces today, from what was measured then:

- **flows** (daily.csv): DWR's Dayflow, water years 1970-1983 (ref:dwr2024dayflow):
  the Sacramento at Freeport, the Yolo Bypass, the San Joaquin at Vernalis,
  the Cosumnes, the Mokelumne, the other eastside streams (to DSM2's
  Calaveras), the CVP's and SWP's exports, the Contra Costa Canal, and the
  net channel depletion (CD), and the gross channel depletion (GCD) whose
  change from the same days of 2015 (GCD_2015, Dayflow's 1997-2025 results)
  island water use follows;
- **the Sacramento's and San Joaquin's EC** (daily.csv): DWR's Environmental
  Monitoring Program's grab samples at C3 (Greens Landing) and C10 (near
  Vernalis) (ref:emp2024dwq), drawn linearly between the sample days;
- **the tide at Martinez** (hourly.csv): no gauge record at Martinez for
  1977 is published. NOAA's hourly heights at the Golden Gate (9414290,
  ref:noaa_coops; their gaps, all of January and February 1978 among them,
  filled with NOAA's harmonic prediction) carried to Martinez by a linear filter of the last 12
  hours, fitted by least squares on a year when both gauges ran
  (water year 2015, also a drought: Martinez-Amorco Pier, 9415102), both NAVD88;
  then each day's middle and range made Benicia's measured ones (DWR's
  recovered gauge record, ref:lee2025levels; 1.4 km from DSM2's boundary),
  since the filter misses the winter's storms. Benicia is then a check of
  the boundary only; Collinsville, Antioch and Rio Vista are the judges;
- **Martinez's EC** (hourly.csv): DWR's G-model (ref:dwr2001gmodel), as DWR's
  planning studies make Martinez's EC, from Dayflow's net Delta outflow and
  that tide (gmodel.py).

What the run is judged against (samples.csv, measured.csv), all measured, none
of it the model's:

- EMP's grab samples of surface EC across the Delta and Suisun Bay, about
  twice a month, at their own times (ref:emp2024dwq);
- USGS R/V Polaris's salinity at 1 m on its cruises (ref:cloern2016wq), at
  their own times (the record's local time, made PST here);
- the daily highest and lowest water at Collinsville, Antioch and Rio Vista
  (and Benicia, which the boundary's tide is fitted to) from DWR's recovered
  gauge records (ref:lee2025levels), PST, NAVD88.

Each source is fetched over the web; nothing is downloaded beyond the rows
used. Run from the repository's root:

    python tools/validation/history/prepare_1977.py [--out regions/sf-bay-delta/experiments/dutch-slough-barrier-1977]

It prints the tide filter's fit, its fit to Benicia and the G-model's EC against EMP's samples
at D6 (Bulls Head, by Martinez), and writes forcing_check.json beside the tables.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from gmodel import g_model  # noqa: E402

UA = {"User-Agent": "fdmr-runner"}
PST = timezone(timedelta(hours=-8))
FROM, TO = datetime(1976, 12, 1, tzinfo=PST), datetime(1978, 4, 1, tzinfo=PST)  # the tables' span: the run and a lead-in
FIT_FROM, FIT_TO = "20141001", "20150930"  # the tide filter's year: both gauges, a drought year
LAGS = 13  # hours: Martinez from the Golden Gate's last 13 hourly heights
NGVD = 2.68  # ft: NAVD88 less NGVD29 at Martinez, as DWR's planning script takes it (ref:dwr2001gmodel)
FT = 0.3048

DAYFLOW = "a0a46a1d-bec5-4db9-b331-655e306860ba"  # Dayflow results 1970-1983 (data.cnra.ca.gov)
DAYFLOW_LATER = "21c377fe-53b8-4bd6-9e1f-2025221be095"  # Dayflow results 1997-2025
REFERENCE_YEAR = 2015  # the experiment's forcing.reference_year: DWR's series for every day come from it
EMP = "9e52e355-954c-4d81-b531-cd9ea255d72e"  # EMP discrete water quality 1975-2023 (edi.458.12, data.cnra.ca.gov)
POLARIS = ("https://www.sciencebase.gov/catalog/file/get/64248ee5d34e370832fe343d?"
           "f=__disk__6c%2F7d%2Fd4%2F6c7dd41b0ac1558cb88bf9cd07744932fe09dcc2")
LEE = "https://zenodo.org/api/records/15232603/files/{}.csv/content"
LEVELS = {"BEN": "Suisun_Bay_Benicia", "CSE": "Sacramento_R_Collinsville", "ANH": "San_Joaquin_R_Antioch",
          "RVB": "Sacramento_R_Rio_Vista"}
# EMP's stations in DSM2's channels over the run (the experiment's stations, experiments_history.toml).
EMP_STATIONS = ["C7", "C9", "D4", "D6", "D7", "D8", "D9", "D10", "D12", "D14A", "D15", "D16", "D19", "D22",
                "D24", "D26", "D28A", "MD10", "P8", "P10", "P12"]
POLARIS_STATIONS = {"2": "USGS-2", "3": "USGS-3", "4": "USGS-4", "5": "USGS-5", "6": "USGS-6", "7": "USGS-7",
                    "8": "USGS-8", "652": "USGS-652", "657": "USGS-657", "659": "USGS-659", "662": "USGS-662"}


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def ckan_sql(sql: str) -> list[dict]:
    u = "https://data.cnra.ca.gov/api/3/action/datastore_search_sql?" + urllib.parse.urlencode({"sql": sql})
    return json.loads(get(u))["result"]["records"]


def noaa_hourly(station: str, begin: str, end: str, product: str = "hourly_height") -> dict[datetime, float]:
    """Hourly heights, or with product "predictions" NOAA's harmonic
    predictions (m NAVD88, local standard time), a year a request."""
    out = {}
    a = datetime.strptime(begin, "%Y%m%d")
    z = datetime.strptime(end, "%Y%m%d")
    while a <= z:
        b = min(z, a + timedelta(days=364))
        q = urllib.parse.urlencode({"station": station, "product": product, "begin_date": a.strftime("%Y%m%d"),
                                    "end_date": b.strftime("%Y%m%d"), "datum": "NAVD", "units": "metric",
                                    "time_zone": "lst", "format": "csv", "application": "fdmr",
                                    **({"interval": "h"} if product == "predictions" else {})})
        text = get("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?" + q).decode()
        for r in csv.DictReader(io.StringIO(text)):
            r = {k.strip(): v for k, v in r.items()}
            v = (r.get("Water Level") or r.get("Prediction") or "").strip()
            if v:
                out[datetime.strptime(r["Date Time"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=PST)] = float(v)
        a = b + timedelta(days=1)
    return out


def hours(a: datetime, b: datetime) -> list[datetime]:
    n = int((b - a).total_seconds() // 3600)
    return [a + timedelta(hours=k) for k in range(n)]


def fir(x: np.ndarray, coef: np.ndarray) -> np.ndarray:
    """y[t] = coef[0] + sum_k coef[k + 1] x[t - k]; NaN where any lag is missing."""
    n, k = len(x), len(coef) - 1
    y = np.full(n, np.nan)
    for t in range(k - 1, n):
        w = x[t - k + 1: t + 1][::-1]
        if np.isfinite(w).all():
            y[t] = coef[0] + float(coef[1:] @ w)
    return y


def fit_tide() -> tuple[np.ndarray, dict]:
    gg = noaa_hourly("9414290", FIT_FROM, FIT_TO)
    mz = noaa_hourly("9415102", FIT_FROM, FIT_TO)
    ts = sorted(gg)
    x = np.array([gg[t] for t in ts])
    y = np.array([mz.get(t, np.nan) for t in ts])
    rows, target = [], []
    for t in range(LAGS - 1, len(ts)):
        w = x[t - LAGS + 1: t + 1][::-1]
        if np.isfinite(w).all() and np.isfinite(y[t]):
            rows.append(np.concatenate([[1.0], w]))
            target.append(y[t])
    a, b = np.array(rows), np.array(target)
    coef, *_ = np.linalg.lstsq(a, b, rcond=None)
    r = a @ coef - b
    return coef, {"hours": len(b), "rmse_m": round(float(np.sqrt((r ** 2).mean())), 3),
                  "r2": round(float(1 - r.var() / b.var()), 4), "lags_h": LAGS, "fit_on": [FIT_FROM, FIT_TO],
                  "coef": [round(float(c), 5) for c in coef]}


def godin(x: np.ndarray, per_hour: int) -> np.ndarray:
    """Godin's filter: running means over 24, 24 and 25 hours (ref:godin1972), held at the ends."""
    out = x.astype(float)
    for h in (24, 24, 25):
        w = h * per_hour
        k = np.ones(w) / w
        m = np.convolve(out, k, mode="same")
        half = w // 2
        m[:half], m[-half:] = m[half], m[-half - 1]
        out = m
    return out


def dayflow() -> dict[str, dict]:
    recs = ckan_sql(f'SELECT * FROM "{DAYFLOW}" WHERE "Year" IN (\'1976\',\'1977\',\'1978\')')
    out = {}
    for r in recs:
        d = datetime.strptime(r["Date"], "%m/%d/%Y").strftime("%Y-%m-%d")
        out[d] = r
    return out


def add_gross_depletion(path: Path) -> None:
    """Add Dayflow's gross channel depletion (GCD) for each day, and for the
    same calendar day of the reference year (GCD_2015), to daily.csv (#170).
    Island water use follows GCD less GCD_2015, added to DWR's own series for
    the reference day. Dayflow's net CD is on another footing than DWR's
    per-node series (July 2015: Dayflow 4,345 cfs, DWR's series 2,902 net),
    and its rain term (April 2015: 1,184 cfs; April 1977: 60) is not DWR's
    either; its gross depletion, without the rain, says how much more water
    1977's islands used than 2015's."""
    old = {datetime.strptime(r["Date"], "%m/%d/%Y").strftime("%Y-%m-%d"): r["GCD"]
           for r in ckan_sql(f'SELECT "Date","GCD" FROM "{DAYFLOW}" WHERE "Year" IN (\'1976\',\'1977\',\'1978\')')}
    recs = ckan_sql(f'SELECT "Date","GCD" FROM "{DAYFLOW_LATER}" WHERE "Year" = \'{REFERENCE_YEAR}\'')
    ref = {datetime.strptime(r["Date"], "%m/%d/%Y").strftime("%m-%d"): r["GCD"] for r in recs}
    col = f"GCD_{REFERENCE_YEAR}"
    lines = path.read_text(encoding="utf-8").splitlines()
    head = [ln for ln in lines if ln.startswith("#")]
    rows = list(csv.DictReader(ln for ln in lines if not ln.startswith("#")))
    drop = {"GCD", col, f"CD_{REFERENCE_YEAR}"}
    names = [c for c in rows[0] if c not in drop] + ["GCD", col]
    for r in rows:
        md = r["time"][5:10]
        r["GCD"] = old.get(r["time"][:10], "")
        r[col] = ref.get(md) or ref.get("02-28" if md == "02-29" else md, "")
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write("\n".join(head) + "\n")
        w = csv.DictWriter(f, names, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{path}: GCD and {col} from Dayflow for {sum(1 for r in rows if r['GCD'] != '' and r[col] != '')} "
          f"of {len(rows)} days")


def emp() -> list[dict]:
    stations = ",".join(f"'{s}'" for s in EMP_STATIONS + ["C3", "C10"])
    return ckan_sql(f'SELECT "Station","Date","Time","SpCndSurface","TotChloride" FROM "{EMP}" '
                    f'WHERE "Date" >= \'1976-11-01\' AND "Date" < \'1978-04-30\' AND "Station" IN ({stations})')


def us_dst(t: datetime) -> bool:
    """Daylight time in the US, 1976-1978: last Sunday of April to last Sunday of October, 2 am."""
    def last_sunday(y: int, m: int) -> datetime:
        d = datetime(y, m + 1, 1) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    a, b = last_sunday(t.year, 4) + timedelta(hours=2), last_sunday(t.year, 10) + timedelta(hours=2)
    return a <= t.replace(tzinfo=None) < b


def lee_levels() -> dict[str, dict[str, tuple[float | None, float | None]]]:
    """Each station's daily highest and lowest water over the tables' span (m NAVD88, PST; ref:lee2025levels)."""
    out: dict[str, dict] = {}
    for code, name in LEVELS.items():
        text = get(LEE.format(name)).decode("utf-8", errors="replace").splitlines()
        head = next(i for i, line in enumerate(text) if line.startswith("Year"))
        days: dict[str, tuple] = {}
        for line in text[head + 1:]:
            p = line.split(",")
            if len(p) < 14:
                continue
            d = f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
            if not (FROM.strftime("%Y-%m-%d") <= d < TO.strftime("%Y-%m-%d")):
                continue
            hi = float(p[5]) if p[5].strip().lower() != "nan" and float(p[6] or 0) > 0 else None
            lo = float(p[12]) if p[12].strip().lower() != "nan" and float(p[13] or 0) > 0 else None
            days[d] = (hi, lo)
        out[code] = days
    return out


def to_benicia(mtz: np.ndarray, hrs: list[datetime], ben: dict) -> tuple[np.ndarray, dict]:
    """The filtered tide made to meet Benicia's measured day: each day's
    middle (between its highest and lowest) moved to Benicia's, and its range
    scaled to Benicia's (the ratio kept within 0.6 to 1.6), both drawn
    linearly between the days' middles. Benicia's gauge stood 1.4 km from
    DSM2's Martinez boundary; the Golden Gate's filter alone misses the
    winter's storms and floods (to 1.2 m in January 1978, when it was
    within 4 cm from September to December 1977). A day Benicia lacks keeps
    the filter's."""
    day = np.array([t.strftime("%Y-%m-%d") for t in hrs])
    names = sorted(set(day))
    mid_m, rng_m, mid_b, rng_b = [], [], [], []
    for d in names:
        v = mtz[day == d]
        hi, lo = ben.get(d, (None, None))
        mid_m.append((v.max() + v.min()) / 2)
        rng_m.append(v.max() - v.min())
        ok = hi is not None and lo is not None and hi > lo
        mid_b.append((hi + lo) / 2 if ok else np.nan)
        rng_b.append(hi - lo if ok else np.nan)
    mid_m, rng_m, mid_b, rng_b = map(np.array, (mid_m, rng_m, mid_b, rng_b))
    shift = mid_b - mid_m
    ratio = np.clip(rng_b / rng_m, 0.6, 1.6)
    have = np.isfinite(shift)
    x = np.arange(len(names)) + 0.5
    th = (np.arange(len(hrs)) + 0.5) / 24.0
    sh = np.interp(th, x[have], shift[have])
    ra = np.interp(th, x[have], ratio[have])
    mm = np.interp(th, x, mid_m)
    out = mm + sh + ra * (mtz - mm)
    hi_err = [out[day == d].max() - ben[d][0] for d in names if ben.get(d, (None,))[0] is not None]
    return out, {"days_fitted": int(have.sum()), "days_kept": int((~have).sum()),
                 "shift_m_mean": round(float(np.nanmean(shift)), 3), "shift_m_largest": round(float(np.nanmax(np.abs(shift))), 3),
                 "range_ratio_mean": round(float(np.nanmean(ratio)), 3),
                 "highs_after_mean_abs_m": round(float(np.mean(np.abs(hi_err))), 3)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "regions/sf-bay-delta/experiments/dutch-slough-barrier-1977")
    ap.add_argument("--gross-depletion-only", action="store_true",
                    help="only add Dayflow's gross channel depletion, 1977's and the reference year's, to an "
                         "existing daily.csv (#170)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.gross_depletion_only:
        add_gross_depletion(a.out / "daily.csv")
        return
    check: dict = {}

    # The tide: the Golden Gate carried to Martinez.
    coef, check["tide_filter"] = fit_tide()
    print("tide filter (Golden Gate to Martinez):", check["tide_filter"])
    hrs = hours(FROM, TO)
    gg = noaa_hourly("9414290", (FROM - timedelta(days=2)).strftime("%Y%m%d"), TO.strftime("%Y%m%d"))
    lead = [FROM - timedelta(hours=k) for k in range(LAGS - 1, 0, -1)]
    xg = np.array([gg.get(t, np.nan) for t in lead + hrs])
    gaps = int(np.isnan(xg).sum())
    # The gauge's gaps (all of January and February 1978; low waters clipped in early August 1977)
    # filled with NOAA's harmonic prediction for the hour plus the measured residual, drawn linearly
    # across a gap of up to 12 hours from the hours either side, and nought across a longer one.
    pred = noaa_hourly("9414290", (FROM - timedelta(days=2)).strftime("%Y%m%d"), TO.strftime("%Y%m%d"), "predictions")
    xp = np.array([pred.get(t, np.nan) for t in lead + hrs])
    idx = np.arange(len(xg))
    ok = np.isfinite(xg)
    res = np.interp(idx, idx[ok], (xg - xp)[ok])
    gap_len = np.zeros(len(xg), dtype=int)  # each missing hour's gap's length
    k = 0
    while k < len(xg):
        j = k
        while j < len(xg) and not ok[j]:
            j += 1
        gap_len[k:j] = j - k
        k = max(j, k + 1)
    xg = np.where(ok, xg, xp + np.where(gap_len <= 12, res, 0.0))
    if not np.isfinite(xg).all():
        raise SystemExit("the Golden Gate's tide has hours neither measured nor predicted")
    mtz = fir(xg, coef)[len(lead):]
    check["golden_gate_filled"] = {"hours": gaps, "by_the_prediction_alone": int((gap_len > 12).sum())}
    levels = lee_levels()
    mtz, check["benicia_fit"] = to_benicia(mtz, hrs, levels["BEN"])
    print("tide at Martinez fitted to Benicia's daily highs and lows:", check["benicia_fit"])

    # Flows, and Martinez's EC from outflow and tide.
    df = dayflow()
    days = [(FROM + timedelta(days=k)).strftime("%Y-%m-%d") for k in range((TO - FROM).days)]
    missing = [d for d in days if d not in df]
    if missing:
        raise SystemExit(f"Dayflow lacks {len(missing)} days, first {missing[0]}")
    out_cfs = np.array([float(df[d]["OUT"]) for d in days])
    # 15-minute steps, from 21 hours before the first day (the G-model's lags).
    q_t = np.arange(len(days) * 96) / 96.0  # days from FROM
    ndo = np.interp(q_t, np.arange(len(days)) + 0.5, out_cfs)  # daily values at noon, drawn linearly
    z_h = np.arange(len(hrs)) / 24.0
    stage = np.interp(np.arange(-84, len(q_t)) / 96.0, z_h, mtz / FT - NGVD)  # ft NGVD29
    rms = godin(np.abs(stage[84:]), 4)
    ec15 = g_model(ndo, stage, rms)
    ec_h = ec15[::4][: len(hrs)]

    # EC at the two rivers' boundaries, from EMP's samples.
    samples = emp()
    by = {}
    for r in samples:
        by.setdefault(r["Station"], []).append(r)

    def river_ec(station: str) -> np.ndarray:
        pts = sorted((datetime.fromisoformat(r["Date"][:10]).replace(tzinfo=PST), float(r["SpCndSurface"]))
                     for r in by.get(station, []) if r["SpCndSurface"] not in (None, ""))
        x = np.array([(t - FROM).days for t, _ in pts], dtype=float)
        return np.interp(np.arange(len(days)), x, np.array([v for _, v in pts]))

    sac_ec, sjr_ec = river_ec("C3"), river_ec("C10")

    with open(a.out / "daily.csv", "w", newline="", encoding="utf-8") as f:
        f.write("# Dayflow (ref:dwr2024dayflow), cfs; EMP's C3 and C10 EC (ref:emp2024dwq), uS/cm, drawn between samples. "
                "Written by tools/validation/history/prepare_1977.py.\n")
        w = csv.writer(f, lineterminator="\n")
        cols = ["SAC", "YOLO", "CSMR", "MOKE", "MISC", "SJR", "CCC", "SWP", "CVP", "CD", "OUT"]
        w.writerow(["time", *cols, "sac_ec", "sjr_ec", "zero"])
        for i, d in enumerate(days):
            w.writerow([d, *[df[d][c] for c in cols], round(float(sac_ec[i])), round(float(sjr_ec[i])), 0])
    add_gross_depletion(a.out / "daily.csv")
    with open(a.out / "hourly.csv", "w", newline="", encoding="utf-8") as f:
        f.write("# Golden Gate hourly height (NOAA 9414290, ref:noaa_coops), m NAVD88; Martinez's tide from it "
                "(ft NAVD88) and Martinez's EC by DWR's G-model (ref:dwr2001gmodel), uS/cm. PST. "
                "Written by tools/validation/history/prepare_1977.py.\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["time", "golden_gate_m", "mtz_stage_ft", "mtz_ec"])
        for i, t in enumerate(hrs):
            w.writerow([t.strftime("%Y-%m-%dT%H:%M"), round(float(xg[len(lead) + i]), 3), round(float(mtz[i] / FT), 3),
                        round(float(ec_h[i]))])

    # Samples: EMP's EC and Polaris's salinity, each at its own time (PST).
    rows = []
    d6 = []
    for r in samples:
        if r["Station"] not in EMP_STATIONS or r["SpCndSurface"] in (None, ""):
            continue
        hh, mm = ((r["Time"] or "12:00").split(":") + ["0"])[:2]
        t = datetime.fromisoformat(r["Date"][:10]) + timedelta(hours=int(hh), minutes=int(mm))
        rows.append({"station": r["Station"], "time": t.strftime("%Y-%m-%dT%H:%M"), "quantity": "ec",
                     "value": float(r["SpCndSurface"]), "source": "emp2024dwq"})
        if r["Station"] == "D6":
            d6.append((t, float(r["SpCndSurface"])))
    pol = get(POLARIS).decode("utf-8-sig")
    for r in csv.DictReader(io.StringIO(pol)):
        if r["Station_Number"] not in POLARIS_STATIONS or not r["Salinity"] or float(r["Depth"] or 99) > 1.0:
            continue
        local = datetime.strptime(f"{r['Date']} {r['Time']}", "%m/%d/%y %H:%M")
        if not (FROM.replace(tzinfo=None) <= local < TO.replace(tzinfo=None)):
            continue
        t = local - timedelta(hours=1) if us_dst(local) else local  # the record's local time, made PST
        rows.append({"station": POLARIS_STATIONS[r["Station_Number"]], "time": t.strftime("%Y-%m-%dT%H:%M"),
                     "quantity": "salinity", "value": float(r["Salinity"]), "source": "cloern2016wq"})
    rows.sort(key=lambda r: (r["station"], r["time"]))
    with open(a.out / "samples.csv", "w", newline="", encoding="utf-8") as f:
        f.write("# Grab samples at their own times, PST: EMP surface EC (uS/cm, ref:emp2024dwq) and USGS Polaris "
                "salinity at 1 m (psu, ref:cloern2016wq). Written by tools/validation/history/prepare_1977.py.\n")
        w = csv.DictWriter(f, ["station", "time", "quantity", "value", "source"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # The G-model's EC against EMP at D6 (Bulls Head, 1.4 km east of DSM2's Martinez boundary).
    pairs = []
    for t, v in d6:
        k = int(round((t.replace(tzinfo=PST) - FROM).total_seconds() / 3600))
        if 0 <= k < len(hrs):
            pairs.append((v, float(ec_h[k])))
    if pairs:
        g = np.array([p[0] for p in pairs])
        m = np.array([p[1] for p in pairs])
        check["g_model_vs_emp_d6"] = {"samples": len(g), "measured_mean": round(float(g.mean())),
                                      "g_model_mean": round(float(m.mean())), "mean_difference": round(float((m - g).mean())),
                                      "mean_abs_difference": round(float(np.abs(m - g).mean()))}
        print("G-model against EMP D6:", check["g_model_vs_emp_d6"])

    # EMP's chloride against its EC, 1977-78, across the western and central Delta: the relation the
    # experiment converts the model's EC by, to set it beside DWR's chloride figures.
    cl = [(float(r["SpCndSurface"]), float(r["TotChloride"])) for r in samples
          if r["Station"] in ("D12", "D14A", "D15", "D16", "D19", "D26", "D28A")
          and r["SpCndSurface"] not in (None, "") and r["TotChloride"] not in (None, "")]
    if cl:
        x, y = np.array([p[0] for p in cl]), np.array([p[1] for p in cl])
        slope, icpt = np.polyfit(x, y, 1)
        resid = y - (slope * x + icpt)
        check["chloride_from_ec"] = {"samples": len(x), "slope": round(float(slope), 4), "intercept": round(float(icpt), 1),
                                     "rmse_mg_l": round(float(np.sqrt((resid ** 2).mean())), 1)}
        print("chloride from EC (EMP, western and central Delta):", check["chloride_from_ec"])

    # Daily highest and lowest water (Lee et al.), m NAVD88, PST.
    meas = [{"station": code, "date": d, "quantity": q, "value": v}
            for code, by_day in levels.items() for d, hl in sorted(by_day.items())
            for q, v in (("stage_high", hl[0]), ("stage_low", hl[1])) if v is not None]
    with open(a.out / "measured.csv", "w", newline="", encoding="utf-8") as f:
        f.write("# Daily highest and lowest water, m NAVD88, PST, from DWR's recovered gauge records (ref:lee2025levels). "
                "Written by tools/validation/history/prepare_1977.py.\n")
        w = csv.DictWriter(f, ["station", "date", "quantity", "value"], lineterminator="\n")
        w.writeheader()
        w.writerows(meas)
    check["written"] = {"days": len(days), "hours": len(hrs), "samples": len(rows), "levels": len(meas)}
    (a.out / "forcing_check.json").write_text(json.dumps(check, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("written:", check["written"])


if __name__ == "__main__":
    main()
