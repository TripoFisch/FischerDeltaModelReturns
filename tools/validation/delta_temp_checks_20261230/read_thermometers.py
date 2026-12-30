"""Materialise the six pre-selected thermometer series from the exact November receipt."""
from pathlib import Path
import csv
import hashlib
import json
import math
import sqlite3
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[3]
SETTINGS = ROOT / 'regions/sf-bay-delta/dsm2.toml'
ARCHIVE = "5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da"
ISSUE = 1795089600
END = 1796284800
STEP = 900
SITES = {"MAL": 437, "RVB": 430, "BDL": 517, "HOL": 117, "OH4": 90, "TRN": 172}
FIELDS = ("t", "site", "channel", "value", "qualifier", "fetched_at")


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def export(path, out):
    if digest(path) != ARCHIVE:
        raise ValueError("Expected the original published November observations")
    cfg = tomllib.loads(SETTINGS.read_text())
    sites = cfg["temp_checks"]
    if {r["site"]: r["channel"] for r in sites} != SITES or len(sites) != len(SITES):
        raise ValueError("Check locations changed")
    if any(r["site"] in SITES for r in cfg["temperature"]["water"]):
        raise ValueError("Temperature source overlaps a check site")
    meta = {"archive_sha256": ARCHIVE, "issue": ISSUE, "end": END, "sites": {}}
    s = sqlite3.connect(path.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    with out.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        for g in sites:
            if (g["source"], g["parameter"], g["duration"]) != ("cdec", "water_temperature", "E"):
                raise ValueError("Wrong gauge type")
            site = g["site"]
            entry = meta["sites"][site] = dict(g, unit="degC", invalid=0, off_clock=0, used=0, flagged=0)
            for t, x, q, fetched, unit in s.execute(
                "SELECT o.t,o.value,o.qualifier,o.fetched_at,s.unit FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ? ORDER BY o.t",
                (g["source"], site, g["parameter"], ISSUE-25*3600, END),
            ):
                if unit != "degC":
                    raise ValueError("Wrong unit")
                if x is None or not math.isfinite(x) or not -2 <= x <= 45:
                    entry["invalid"] += 1
                elif q:
                    entry["flagged"] += 1
                elif t % STEP:
                    entry["off_clock"] += 1
                else:
                    entry["used"] += 1
                    writer.writerow((t, site, g["channel"], x, q, fetched))
    s.close()
    meta['extract_sha256'] = digest(out)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    export(Path(sys.argv[1]), Path(sys.argv[2]))
