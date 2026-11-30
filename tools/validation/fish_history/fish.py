"""What the fish importers (#183) share: the tidy table's columns, the
species, where a sample lies (areas.toml), each source's terms, and where
their files are read from and written to.

The tidy table: one row per sample (or month and place), species, life
stage and measure:

  date        the sample's local date (YYYY-MM-DD), or its month (YYYY-MM)
  place       the source's own station or section code
  area        a coarse area of the estuary (areas.toml), or "outside"
  reach       the model reach it lies in (regions/sf-bay-delta/region.toml), "|"
              between several; empty where none
  species     a key of SPECIES (the fishing rules' own keys where they have one)
  life_stage  as the source gives it (the Bay Study's age classes, CVAS's
              "angler catch"), or by length (LIFE_STAGE_MM): "juvenile-size",
              "adult-size" or "unmeasured"
  measure     what is counted: catch, kept, released, angler_hours, ...
  value       the number
  units       its units
  source      the importer (SOURCES)

Sample-level tables (each tow's time and water) sit beside it, keyed by the
same sample id.

Downloaded files are data only: nothing in them is run. The data directory is
`--data` or FDMR_FISH_DATA, each source in its own folder as downloaded
(<data>/<source>/...). Outputs go to `--out` or FDMR_FISH_OUT, by default
~/.cache/fdmr/fish_history: never inside the repository, because some
sources' terms do not allow their data or what is derived from them to be
published (SOURCES[...]["publish"]).
"""

from __future__ import annotations

import csv
import gzip
import math
import os
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGION = ROOT / "regions" / "sf-bay-delta"

COLUMNS = ["date", "place", "area", "reach", "species", "life_stage", "measure", "value", "units", "source"]

# Each source: the folder it is downloaded to, its reference, its terms as
# stated, and whether aggregates made from it may go into the repository's
# results (and so be published). False until the owner of the data agrees.
SOURCES = {
    "cdfw-cvas": {"ref": "ref:cdfw_cvas", "publish": False,
                  "terms": "CC BY on the portal, but the metadata asks users to contact the project's lead before use"},
    "ltmrdata-github": {"ref": "ref:ltmrdata", "publish": True,
                        "terms": "IEP survey data published on EDI under CC BY 4.0 (edi.1075.1); the package's code is GPL-3.0"},
    "cdfw-bay-study": {"ref": "ref:cdfw_baystudy", "publish": True,
                       "terms": "CDFW's public file library; the same survey is on EDI under CC BY 4.0"},
    "swg21-foodwebs-baystudy": {"ref": "ref:swg21_foodwebs", "publish": False,
                                "terms": "no licence stated: internal checks only; ask the working group before publishing"},
    "ceden-tissue": {"ref": "ref:ceden_tissue", "publish": False,
                     "terms": "no licence field set on data.ca.gov"},
}

# The species the fishing rules name (regions/sf-bay-delta/fishing.toml), with
# each source's name or code for it. `rules` are the fishing rules each
# record bears on: Chinook's runs cannot be told apart in these data.
SPECIES = {
    "white_sturgeon": {"taxa": "Acipenser transmontanus", "baystudy": "WHISTU", "ceden": "White Sturgeon",
                       "rules": ["white_sturgeon"]},
    "green_sturgeon": {"taxa": "Acipenser medirostris", "baystudy": "GRESTU", "ceden": "Green Sturgeon",
                       "rules": ["green_sturgeon"]},
    "striped_bass": {"taxa": "Morone saxatilis", "baystudy": "STRBAS", "ceden": "Striped Bass", "rules": ["striped_bass"]},
    "american_shad": {"taxa": "Alosa sapidissima", "baystudy": "AMESHA", "ceden": "American Shad",
                      "rules": ["american_shad"]},
    "chinook_salmon": {"taxa": "Oncorhynchus tshawytscha", "baystudy": "CHISAL", "ceden": "Chinook Salmon",
                       "rules": ["fall_run_chinook", "winter_run_chinook", "spring_run_chinook"]},
}

# Fork length (mm) from which a fish is counted "adult-size", only to split
# the tables; nothing is scored by it. Striped bass: the legal minimum, 18
# inches (ref:ccr14_575, total length, so a little generous on fork length).
# White sturgeon: 40 inches fork length, the lower end of the slot CDFW's own
# adult study uses as a size class (tools/validation/cdfw_sturgeon). The
# others are FDMR's reading (weak): green sturgeon as white; Chinook 400 mm,
# above the estuary's juveniles and most jacks; American shad 280 mm, the
# spawning run's smallest.
LIFE_STAGE_MM = {"striped_bass": 457.0, "white_sturgeon": 1016.0, "green_sturgeon": 1016.0, "chinook_salmon": 400.0,
                 "american_shad": 280.0}


def life_stage(species: str, length_mm: float | None) -> str:
    if length_mm is None or not math.isfinite(length_mm) or length_mm <= 0:
        return "unmeasured"
    return "adult-size" if length_mm >= LIFE_STAGE_MM[species] else "juvenile-size"


def data_dir(arg: str | None) -> Path:
    d = arg or os.environ.get("FDMR_FISH_DATA")
    if not d:
        raise SystemExit("say where the downloaded data are: --data DIR or FDMR_FISH_DATA")
    return Path(d)


def out_dir(arg: str | None) -> Path:
    """Where outputs go: never inside the repository."""
    d = Path(arg or os.environ.get("FDMR_FISH_OUT") or Path.home() / ".cache" / "fdmr" / "fish_history").resolve()
    if d == ROOT or ROOT in d.parents:
        raise SystemExit(f"{d} is inside the repository: the importers' outputs are kept outside it (some sources' terms)")
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_csv(path: Path, rows, columns: list[str]) -> int:
    """Write rows (dicts) as CSV, gzipped if the name ends .gz; how many."""
    n = 0
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
            n += 1
    return n


def read_csv(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---- Where a point lies ------------------------------------------------------------------


def areas_config() -> dict:
    return tomllib.loads((HERE / "areas.toml").read_text(encoding="utf-8"))


class Places:
    """A point's area and reach (areas.toml): the first box holding it, else
    the nearest river reach's line within `river_within_m`."""

    def __init__(self, region: Path = REGION, cfg: dict | None = None):
        import json

        self.cfg = cfg or areas_config()
        self.boxes = self.cfg["area"]
        self.lines = {}
        for r in self.cfg.get("river_reaches", []):
            p = region / f"{r}.json"
            if p.exists():
                self.lines[r] = json.loads(p.read_text(encoding="utf-8"))["coords"]
        self.within = float(self.cfg.get("river_within_m", 2000.0))
        self._memo: dict[tuple, tuple[str, str]] = {}

    def of(self, lon: float | None, lat: float | None) -> tuple[str, str]:
        if lon is None or lat is None or not (math.isfinite(lon) and math.isfinite(lat)):
            return "", ""
        key = (round(lon, 5), round(lat, 5))
        if key not in self._memo:
            self._memo[key] = self._find(*key)
        return self._memo[key]

    def _find(self, lon: float, lat: float) -> tuple[str, str]:
        for a in self.boxes:
            w, s, e, n = a["box"]
            if w <= lon <= e and s <= lat <= n:
                return a["id"], a["reach"]
        best, reach = self.within, ""
        for r, line in self.lines.items():
            d = distance_to_line_m(lon, lat, line)
            if d < best:
                best, reach = d, r
        return (f"{reach}_river" if reach and reach != "river" else ("sacramento_river" if reach else "outside")), reach


def distance_to_line_m(lon: float, lat: float, line: list) -> float:
    """Shortest distance (m) from a point to a lon/lat polyline, on a local
    flat projection (good to well under 1% over a few km)."""
    kx = 111_320.0 * math.cos(math.radians(lat))
    ky = 110_540.0
    best = math.inf
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        ax, ay = (x0 - lon) * kx, (y0 - lat) * ky
        bx, by = (x1 - lon) * kx, (y1 - lat) * ky
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / L))
        best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best
