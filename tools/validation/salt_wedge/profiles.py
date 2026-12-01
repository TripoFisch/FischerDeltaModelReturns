"""Rijkswaterstaat's measured salt at several depths along the Nieuwe Waterweg
and the Nieuwe Maas: the data the two-layer salt-wedge block is to be tested
against (docs/design/salt-wedge.md, #179).

Two commands, both reading Rijkswaterstaat's WaterWebservices (DDAPI 2.0,
ref:rws_ddapi), no key:

    inventory   how many readings each station has, by quantity, sampling
                depth and year (OphalenAantalWaarnemingen); one request per
                station and quantity, about a minute each
    fetch       one station's readings over a period, every depth kept apart
                (OphalenWaarnemingen, in 30-day pieces), as a CSV

Nothing is written into the repository: `fetch` writes where --out says, and
`inventory` prints a table (and with --json writes the counts).

    python tools/validation/salt_wedge/profiles.py inventory --json /tmp/inventory.json
    python tools/validation/salt_wedge/profiles.py fetch rotterdam.lekhaven 2026-10-30 2026-11-27 --out /tmp/lekhaven.csv

Why depths are kept apart. The network's chloride check (tools/validation/
rhine_meuse_tidal/check.py) takes the mean over a station's sensors, what a
well-mixed one-dimensional model is compared with. A two-layer block is
compared with each sensor at its own level: whether the sensor is in the
upper layer or the wedge at that moment is the model's answer to score.

How readings are read, as fdmr_adapters.rws reads them: only values with no
averaging applied (WaardeBewerkingsMethode "NVT"); quality codes above 50
dropped; values above 40 000 mg/L dropped as fill values (99999 at Hoek van
Holland's middle sensor). A sensor's depth is its Bemonsteringshoogte (cm)
on its Referentievlak (NAP for the fixed stations here: a fixed level, not a
depth below the moving surface).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from fdmr_adapters import http  # noqa: E402

BASE = "https://ddapi20-waterwebservices.rijkswaterstaat.nl/ONLINEWAARNEMINGENSERVICES"
MET = timezone(timedelta(hours=1))  # the API's fixed +01:00 (ref:rws_ddapi)
BAD_QUALITY = 50  # codes above this are gaps (as fdmr_adapters.rws)
CL_FILL = 40_000.0  # mg/L: above this a fill value, not water (as rhine_meuse_tidal/check.py)
TIMEOUT_S = 300.0  # a count over decades takes about a minute (measured 30 Nov 2026)

# The quantities: Aquo codes (compartment, quantity, parameter).
QUANTITIES = {
    "chloride": {"Compartiment": {"Code": "OW"}, "Grootheid": {"Code": "CONCTTE"}, "Parameter": {"Code": "Cl"}},
    "conductivity": {"Compartiment": {"Code": "OW"}, "Grootheid": {"Code": "GELDHD"}},
    "salinity": {"Compartiment": {"Code": "OW"}, "Grootheid": {"Code": "SALNTT"}},
}

# Stations from the mouth up the Nieuwe Waterweg and the Nieuwe Maas, and on
# the Oude Maas the wedge also enters past Botlek: every station in
# Rijkswaterstaat's catalogue (METADATASERVICES/OphalenCatalogus, read 30 Nov
# 2026) on those channels with chloride, conductivity or salinity. The
# distances are along the channel from Hoek van Holland, km, to the nearest
# 0.5 km: each station projected onto the network's channel lines
# (regions/rhine-meuse/tidal.json; every station within 600 m of its line),
# by the Nieuwe Waterweg and the Nieuwe Maas, or for the Oude Maas through
# Botlek, 16.9 km up.
STATIONS = [
    ("hoekvanholland", "Hoek van Holland", "Nieuwe Waterweg", 0.0),
    ("maassluis", "Maassluis", "Nieuwe Waterweg", 11.5),
    ("nieuwewaterweg.meetboeinw2", "Nieuwe Waterweg, buoy NW2", "Nieuwe Waterweg", 15.0),
    ("vlaardingen", "Vlaardingen", "Nieuwe Maas", 19.0),
    ("pernis", "Pernis", "Nieuwe Maas", 22.0),
    ("rotterdam.lekhaven", "Rotterdam, Lekhaven", "Nieuwe Maas", 24.5),
    ("brienenoord", "Brienenoord", "Nieuwe Maas", 33.5),
    ("rotterdam.brienenoordbrug", "Rotterdam, Brienenoordbrug", "Nieuwe Maas", 34.5),
    ("kinderdijk.lek", "Kinderdijk (Lek)", "Lek", 41.0),
    ("hoogvliet", "Hoogvliet", "Oude Maas", 18.5),
    ("spijkenisse.oudemaas.brug", "Spijkenisse, Oude Maas bridge", "Oude Maas", 21.0),
    ("spijkenisse.beerenplaat", "Spijkenisse, Beerenplaat", "Oude Maas", 27.5),
]


def stamp(t: datetime) -> str:
    return t.astimezone(MET).strftime("%Y-%m-%dT%H:%M:%S.000+01:00")


def day(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def counts(reply: dict | None) -> dict[tuple, dict[int, int]]:
    """Readings per year from an OphalenAantalWaarnemingen reply, by series:
    (form (Hoedanigheid), unit, sampling depth cm, its reference level,
    instrument code, averaging). Several instruments over the years are
    several series."""
    out: dict[tuple, dict[int, int]] = defaultdict(dict)
    for w in (reply or {}).get("AantalWaarnemingenPerPeriodeLijst", []):
        a, m = w.get("AquoMetadata", {}), w.get("WaarnemingMetadata", {})
        key = ((a.get("Hoedanigheid") or {}).get("Code"), (a.get("Eenheid") or {}).get("Code"),
               m.get("Bemonsteringshoogte"), m.get("Referentievlak"),
               (a.get("MeetApparaat") or {}).get("Code"), (a.get("WaardeBewerkingsMethode") or {}).get("Code"))
        for c in w.get("AantalMetingenPerPeriodeLijst", []):
            y = c["Groeperingsperiode"]["Jaarnummer"]
            out[key][y] = out[key].get(y, 0) + int(c["AantalMetingen"])
    return out


def summarise(by_series: dict[tuple, dict[int, int]]) -> list[dict]:
    """One row per sampling depth: the years it has readings in and how many,
    the series' instruments merged (the same depth measured by a new sensor
    is the same record). Derived (averaged) series are left out."""
    by_depth: dict[tuple, dict[int, int]] = defaultdict(dict)
    for (form, unit, depth, ref, _instrument, averaging), years in by_series.items():
        if averaging not in (None, "NVT"):
            continue
        k = (depth, ref, unit)
        for y, n in years.items():
            by_depth[k][y] = by_depth[k].get(y, 0) + n
    rows = []
    for (depth, ref, unit), years in by_depth.items():
        ys = sorted(years)
        rows.append({"depth_cm": None if depth in (None, "NVT") else int(float(depth)), "reference": ref, "unit": unit,
                     "first": ys[0], "last": ys[-1], "years": len(ys), "readings": sum(years.values()),
                     "per_year_recent": {y: years[y] for y in ys[-3:]}})
    return sorted(rows, key=lambda r: (r["unit"] or "", -(r["depth_cm"] or 0)))


def inventory(sites: list[str], start: str, end: str, post=http.post_json) -> dict:
    out: dict = {}
    for site in sites:
        out[site] = {}
        for q, meta in QUANTITIES.items():
            body = {"LocatieLijst": [{"Code": site}], "AquoMetadataLijst": [meta], "Groeperingsperiode": "Jaar",
                    "Periode": {"Begindatumtijd": stamp(day(start)), "Einddatumtijd": stamp(day(end))}}
            try:
                reply = post(f"{BASE}/OphalenAantalWaarnemingen", body, timeout=TIMEOUT_S)
            except Exception as e:  # a station without the quantity answers 204 or an error; say which
                out[site][q] = {"error": str(e)[:200]}
                continue
            out[site][q] = summarise(counts(reply))
            for r in out[site][q]:
                print(f"{site:28s} {q:12s} {str(r['depth_cm']):>6s} cm {str(r['reference']):6s} {str(r['unit']):6s} "
                      f"{r['first']}-{r['last']} ({r['years']} years) {r['readings']} readings", flush=True)
    return out


def readings(reply: dict | None) -> list[tuple[int, int | None, float]]:
    """(time UTC s, sampling depth cm, value) for each usable reading of an
    OphalenWaarnemingen reply."""
    from fdmr_adapters.units import iso_utc

    rows = []
    for w in (reply or {}).get("WaarnemingenLijst", []):
        if (w.get("AquoMetadata", {}).get("WaardeBewerkingsMethode") or {}).get("Code", "NVT") != "NVT":
            continue
        for m in w.get("MetingenLijst", []):
            md = m.get("WaarnemingMetadata", {})
            code = str(md.get("Kwaliteitswaardecode", "00"))
            v = (m.get("Meetwaarde") or {}).get("Waarde_Numeriek")
            if v is None or v > CL_FILL or (code.isdigit() and int(code) > BAD_QUALITY):
                continue
            try:
                depth = int(float(md.get("Bemonsteringshoogte")))
            except (TypeError, ValueError):
                depth = None
            rows.append((iso_utc(m["Tijdstip"]), depth, float(v)))
    return sorted(set(rows))


def fetch(site: str, quantity: str, start: str, end: str, post=http.post_json) -> list[tuple[int, int | None, float]]:
    rows: list = []
    t, t1 = day(start), day(end)
    while t < t1:
        t2 = min(t + timedelta(days=30), t1)
        body = {"Locatie": {"Code": site},
                "AquoPlusWaarnemingMetadata": {"AquoMetadata": {**QUANTITIES[quantity], "ProcesType": "meting"}},
                "Periode": {"Begindatumtijd": stamp(t), "Einddatumtijd": stamp(t2)}}
        rows += readings(post(f"{BASE}/OphalenWaarnemingen", body, timeout=TIMEOUT_S))
        t = t2
    return sorted(set(rows))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inventory")
    a.add_argument("--sites", nargs="*", default=[s[0] for s in STATIONS])
    a.add_argument("--start", default="1950-01-01")
    a.add_argument("--end", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    a.add_argument("--json", type=Path, help="also write the counts here")
    b = sub.add_parser("fetch")
    b.add_argument("site")
    b.add_argument("start")
    b.add_argument("end")
    b.add_argument("--quantity", default="chloride", choices=sorted(QUANTITIES))
    b.add_argument("--out", type=Path, required=True, help="the CSV to write (outside the repository)")
    args = ap.parse_args()
    if args.cmd == "inventory":
        inv = inventory(args.sites, args.start, args.end)
        if args.json:
            args.json.write_text(json.dumps(inv, indent=1), encoding="utf-8")
    else:
        rows = fetch(args.site, args.quantity, args.start, args.end)
        with args.out.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["time_utc", "depth_cm_nap", args.quantity])
            for t, d, v in rows:
                w.writerow([datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), d, v])
        print(f"{len(rows)} readings at {len({d for _, d, _ in rows})} depths -> {args.out}")


if __name__ == "__main__":
    main()
