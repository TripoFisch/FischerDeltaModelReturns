"""Import IEP's integrated fish surveys, as the LTMRdata package keeps them
(#183; ref:ltmrdata): ten surveys in common columns (Bay Study, DJFMP, EDSM,
FMWT, SKT, SLS, STN, Suisun Marsh, 20-mm and the export facilities' salvage),
each sample with its date and time, place, and the water's temperature and
salinity where measured.

The .rda files are read as data with pyreadr; none of the package's R code is
run. LTMRdata's `Datetime` is stored in UTC (its R code reads the surveys'
Pacific clock times), so it is kept as `time_utc`; `Date` is the local date.

usage:  python -I ltmr.py [--data DIR] [--out DIR] [--surveys FMWT,STN,...]
writes  <out>/ltmr_samples.csv.gz  one row per sample: survey, sample id, station,
                                   lon, lat, area, reach, local date, time (UTC),
                                   method, depth, surface and bottom temperature
                                   and salinity where the survey has them, tow volume or area
        <out>/ltmr_catch.csv.gz    the tidy table for the rules' species: one row per
                                   sample, species and life stage with any catch
                                   (measure "catch", fish per sample); a sample
                                   with none of a species is in ltmr_samples only
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

SOURCE = "ltmrdata-github"
FOLDER = Path("ltmrdata-github") / "data"
SURVEYS = ["Baystudy", "DJFMP", "EDSM", "FMWT", "SKT", "SLS", "STN", "Suisun", "TMM", "Salvage"]
SAMPLE_COLUMNS = ["survey", "sample_id", "station", "lon", "lat", "area", "reach", "date", "time_utc", "method", "depth_m",
                  "temperature_c", "salinity_psu", "temperature_bottom_c", "salinity_bottom_psu", "tow_volume_m3",
                  "tow_area_m2", "source"]
TAXA = {v["taxa"]: k for k, v in fish.SPECIES.items()}


def read(path: Path):
    import pyreadr  # optional: tools/requirements.txt

    return next(iter(pyreadr.read_r(str(path)).values()))


def _f(v) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def local_date(ts):
    """A sample's local date. LTMRdata keeps `Date` as local midnight in UTC
    (08:00 or 07:00); a plain midnight is taken as it is."""
    import pandas as pd

    t = pd.to_datetime(ts)
    if t.dt.tz is None:
        t = t.dt.tz_localize("UTC")
    local = t.dt.tz_convert("America/Los_Angeles").dt.strftime("%Y-%m-%d")
    midnight = (t.dt.hour == 0) & (t.dt.minute == 0)
    return local.where(~midnight, t.dt.strftime("%Y-%m-%d")).fillna("")


def survey_tables(df, survey: str, places: fish.Places) -> tuple[list[dict], list[dict]]:
    """One survey's table (as pyreadr reads it) to its samples and the rules' species' catch."""
    import pandas as pd

    def col(*names):
        for c in names:
            if c in df.columns:
                return pd.to_numeric(first[c], errors="coerce").astype(float)
        return pd.Series(float("nan"), index=first.index)

    first = df.drop_duplicates("SampleID")
    lon, lat = col("Longitude"), col("Latitude")
    where = [places.of(x, y) if pd.notna(x) and pd.notna(y) else ("", "") for x, y in zip(lon, lat)]
    t = pd.to_datetime(first["Datetime"]) if "Datetime" in first.columns else pd.Series(pd.NaT, index=first.index)
    sm = pd.DataFrame({
        "survey": survey, "sample_id": first["SampleID"], "station": first.get("Station"), "lon": lon, "lat": lat,
        "area": [w[0] for w in where], "reach": [w[1] for w in where], "date": local_date(first["Date"]),
        "time_utc": t.dt.strftime("%Y-%m-%dT%H:%MZ").fillna(""),
        "method": first.get("Method"), "depth_m": col("Depth"), "temperature_c": col("Temp_surf"),
        "salinity_psu": col("Sal_surf"), "temperature_bottom_c": col("Temp_bott", "Temp_bot"),
        "salinity_bottom_psu": col("Sal_bot", "Sal_bott"), "tow_volume_m3": col("Tow_volume"),
        "tow_area_m2": col("Tow_area"), "source": SOURCE})
    samples = [{k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in r.items()}
               for r in sm.to_dict("records")]
    by_sample = {s["sample_id"]: s for s in samples}
    sp = df["Taxa"].map(TAXA)
    count = pd.to_numeric(df["Count"], errors="coerce").fillna(0)
    keep = df[sp.notna() & (count > 0)]
    length = pd.to_numeric(keep["Length"], errors="coerce") if "Length" in keep.columns else pd.Series(float("nan"), index=keep.index)
    k = pd.DataFrame({"SampleID": keep["SampleID"], "species": sp[keep.index], "count": count[keep.index],
                      "stage": [fish.life_stage(s, _f(x)) for s, x in zip(sp[keep.index], length)]})
    catch = []
    for (sid, s, st), n in k.groupby(["SampleID", "species", "stage"])["count"].sum().items():
        smp = by_sample[sid]
        catch.append({"date": smp["date"], "place": f"{survey}:{smp['station']}", "area": smp["area"], "reach": smp["reach"],
                      "species": s, "life_stage": st, "measure": "catch", "value": round(float(n), 4),
                      "units": "fish per sample", "source": f"{SOURCE}:{survey}", "sample_id": sid})
    return samples, catch


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data")
    ap.add_argument("--out")
    ap.add_argument("--surveys", default=",".join(SURVEYS))
    a = ap.parse_args(argv)
    d, o = fish.data_dir(a.data) / FOLDER, fish.out_dir(a.out)
    places = fish.Places()
    samples, catch = [], []
    for s in a.surveys.split(","):
        df = read(d / f"{s}.rda")
        sm, ca = survey_tables(df, s, places)
        samples += sm
        catch += ca
        days = sorted(x["date"] for x in sm if x["date"])
        print(f"{s}: {len(df)} rows, {len(sm)} samples, {len(ca)} catch rows, {days[0] if days else ''} to {days[-1] if days else ''}")
    n1 = fish.write_csv(o / "ltmr_samples.csv.gz", samples, SAMPLE_COLUMNS)
    n2 = fish.write_csv(o / "ltmr_catch.csv.gz", catch, fish.COLUMNS + ["sample_id"])
    print(f"wrote {o / 'ltmr_samples.csv.gz'} ({n1} samples) and {o / 'ltmr_catch.csv.gz'} ({n2} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
