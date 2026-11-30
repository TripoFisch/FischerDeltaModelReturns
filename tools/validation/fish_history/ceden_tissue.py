"""Import CEDEN's fish tissue chemistry (#183; ref:ceden_tissue): mercury and
PCBs in striped bass, white sturgeon, Chinook salmon and American shad caught
in the Bay and the Delta, by place and date.

The source is one CSV of about 4.3 GB inside a 100 MB zip: it is read as a
stream from the zip, row by row, and never unpacked. Kept: rows whose
station lies in the Bay or the Delta (areas.toml; that takes in SFEI's
Regional Monitoring Program and the Delta studies, wherever they are
filed), of the four species, for total mercury or a PCB congener, that are
not laboratory quality-control samples. Mercury is kept as reported. PCBs
are summed over the congeners each composite was measured for, a
non-detect counted as zero, with how many congeners were measured: sums over
different congener lists are not the same quantity, so compare like with
like.

usage:  python -I ceden_tissue.py [--data DIR] [--out DIR]
writes  <out>/ceden_tissue.csv.gz (the tidy table, with project, tissue, length and,
        for PCBs, the congeners summed)
"""

from __future__ import annotations

import argparse
import csv
import io
import math
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

SOURCE = "ceden-tissue"
FOLDER = Path("ceden-tissue")
NAMES = {v["ceden"].lower(): k for k, v in fish.SPECIES.items() if k != "green_sturgeon"}
PCB = re.compile(r"^PCB \d{3}$")
NOT_DETECTED = {"ND", "DNQ"}  # not detected; detected but not quantifiable: as zero in a sum
EXTRA = ["project", "tissue", "length_mm", "congeners", "sample_id"]


def _f(v: str) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def date_of(v: str) -> str:
    """CEDEN writes dates as YYYY/MM/DD or MM/DD/YYYY."""
    v = (v or "").strip()[:10]
    if re.match(r"^\d{4}/\d{2}/\d{2}$", v):
        return v.replace("/", "-")
    m = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", v)
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""


def stream(zip_path: Path):
    with zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        with z.open(name) as f:
            yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace", newline=""))


def rows(rows_in, places: fish.Places) -> list[dict]:
    out = []
    pcbs: dict[tuple, dict] = defaultdict(lambda: {"value": 0.0, "n": 0})
    for r in rows_in:
        sp = NAMES.get((r.get("CommonName") or "").strip().lower())
        analyte = (r.get("Analyte") or "").strip()
        if not sp or (analyte != "Mercury" and not PCB.match(analyte)):
            continue
        if r.get("SampleTypeCode", "").strip().upper() in {"LABQA", "CRM", "MS1", "MS2", "LCS", "BLANK"} or "LABQA" in r.get("StationCode", ""):
            continue
        lon, lat = _f(r.get("Longitude")), _f(r.get("Latitude"))
        area, reach = places.of(lon, lat)
        if reach not in ("bay", "delta"):
            continue
        res = _f(r.get("Result"))
        nd = (r.get("ResQualCode") or "").strip() in NOT_DETECTED
        if res is None and not nd:
            continue
        base = {"date": date_of(r.get("SampleDate", "")), "place": r.get("StationCode", ""), "area": area, "reach": reach,
                "species": sp, "life_stage": fish.life_stage(sp, _f(r.get("TLAvgLength(mm)"))),
                "source": SOURCE, "project": r.get("ProjectName", ""), "tissue": r.get("TissueName", ""),
                "length_mm": _f(r.get("TLAvgLength(mm)")), "sample_id": r.get("CompositeID", "")}
        if analyte == "Mercury":
            out.append({**base, "measure": "mercury", "value": 0.0 if nd else res, "units": r.get("Unit", ""), "congeners": ""})
        else:
            k = (base["sample_id"], r.get("ResultReplicate", ""), r.get("Unit", ""))
            p = pcbs[k]
            p.update({kk: vv for kk, vv in base.items()})
            p["units"] = r.get("Unit", "")
            p["value"] += 0.0 if nd else res
            p["n"] += 1
    for p in pcbs.values():
        out.append({**{k: v for k, v in p.items() if k not in ("n",)}, "measure": "pcbs_sum", "congeners": p["n"]})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    d = fish.data_dir(a.data) / FOLDER
    z = sorted(d.glob("tissuedata_*.zip"))[-1]
    rs = rows(stream(z), fish.Places())
    p = fish.out_dir(a.out) / "ceden_tissue.csv.gz"
    n = fish.write_csv(p, rs, fish.COLUMNS + EXTRA)
    days = sorted(r["date"] for r in rs if r["date"])
    print(f"wrote {p}: {n} rows, {days[0]} to {days[-1]}" if days else f"wrote {p}: {n} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
