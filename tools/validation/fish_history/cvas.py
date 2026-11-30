"""Import CDFW's Central Valley Angler Survey (#183; ref:cdfw_cvas): monthly
angler-hours and catch, kept and released, by river section, July 2009 to
December 2016.

Its tables are wide: a row per month and year, a column per survey section.
Numbers carry thousands commas. A "-" is a section not sampled that month,
"not open" a section closed to the fishery, and a value marked "*" is
flagged by CDFW without a stated reason: all three are left out (missing),
never read as zero. Effort is the angler-hours spent targeting the species
(sturgeon's is for all sturgeon); kept and released are expanded catch
estimates. A month with no effort for a species has no catch rate: missing,
not zero catch (Chinook's fishery is mostly July to December).

usage:  python -I cvas.py [--data DIR] [--out DIR]
writes  <out>/cvas_monthly.csv.gz (the tidy table; date is the month)
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

SOURCE = "cdfw-cvas"
FOLDER = Path("cdfw-cvas") / "unzipped" / "dmp000421_data"
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                       "September", "October", "November", "December"], start=1)}
# species -> (effort file's prefix, {measure: catch file's prefix})
FILES = {
    "striped_bass": ("StripedBass", {"kept": "StripedBass", "released": "StripedBass"}),
    "white_sturgeon": ("Sturgeon", {"kept": "SturgeonWhite", "released": "SturgeonWhite"}),
    "green_sturgeon": ("Sturgeon", {"released": "SturgeonGreen"}),  # may not be kept (14 CCR 5.81)
    "american_shad": ("AmericanShad", {"kept": "AmericanShad", "released": "AmericanShad"}),
    "chinook_salmon": ("ChinookSalmon", {"kept": "ChinookSalmon", "released": "ChinookSalmon"}),
}
CATCH_FILE = {"kept": "{}_AnglerCatch_Harvest.csv", "released": "{}_AnglerCatch_Released.csv"}
NUMBER = re.compile(r"^-?[0-9][0-9,]*(\.[0-9]+)?$")


def number(cell: str) -> float | None:
    """A cell's value, or None where it is not a plain number ('-', 'not open', '*' flags, blank)."""
    c = cell.strip()
    return float(c.replace(",", "")) if NUMBER.match(c) else None


def wide(path: Path) -> dict[tuple[str, str], float]:
    """{(YYYY-MM, section): value} from one wide table, missing cells left out."""
    out = {}
    with open(path, encoding="latin-1", newline="") as f:
        rows = csv.reader(f)
        head = next(rows)
        sections = [h.strip() for h in head[2:]]
        for r in rows:
            if len(r) < 2 or r[0].strip() not in MONTHS or not r[1].strip().isdigit():
                continue
            month = f"{int(r[1]):04d}-{MONTHS[r[0].strip()]:02d}"
            for sec, cell in zip(sections, r[2:]):
                v = number(cell)
                if v is not None:
                    out[(month, sec)] = v
    return out


def rows(data: Path) -> list[dict]:
    d = data / FOLDER
    sections = fish.areas_config()["cvas_sections"]
    out = []
    for sp, (effort, catches) in FILES.items():
        files = {"angler_hours": d / f"{effort}_AnglerEffort.csv",
                 **{m: d / CATCH_FILE[m].format(prefix) for m, prefix in catches.items()}}
        tables = {m: wide(p) for m, p in files.items() if p.exists()}
        for measure, t in tables.items():
            for (month, sec), v in sorted(t.items()):
                s = sections.get(sec, {})
                out.append({"date": month, "place": sec, "area": s.get("area", ""), "reach": "|".join(s.get("reaches", [])),
                            "species": sp, "life_stage": "angler catch", "measure": measure, "value": v,
                            "units": "hours" if measure == "angler_hours" else "fish", "source": SOURCE})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rs = rows(fish.data_dir(a.data))
    p = fish.out_dir(a.out) / "cvas_monthly.csv.gz"
    n = fish.write_csv(p, rs, fish.COLUMNS)
    months = sorted({r["date"] for r in rs})
    print(f"wrote {p}: {n} rows, {months[0]} to {months[-1]}" if rs else f"wrote {p}: no rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
