"""Record ARPAV survey metadata and verify the original public downloads."""

from datetime import datetime
from pathlib import Path
import csv
import io
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import checked, read, save

PORTAL = "https://opendata.arpa.veneto.it/"
CATALOGUE = "acque-di-transizione-laguna-di-venezia-monitoraggio-ecologico-"
PRODUCTS = {"catalogue": ("probe", "dati-sonda"), "fisheries": ("fish", "fauna-ittica")}
SPECIES = ("Dicentrarchus labrax", "Sparus aurata", "Acipenser naccarii")


def table(path):
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe"):
        enc = "utf-16"
    else:
        try:
            raw.decode("utf-8-sig")
            enc = "utf-8-sig"
        except UnicodeDecodeError:
            enc = "cp1252"
    source = raw.decode(enc)
    first = source.splitlines()[0]
    delim = max(("\t", ";", ","), key=first.count)
    rows = csv.reader(io.StringIO(source), delimiter=delim)
    header = [v.strip() for v in next(rows)]
    return dict(header=header, encoding=enc, delimiter=delim), rows


def station(row, years):
    site, water, x, y, date = (s.strip() for s in row[:5])
    day = datetime.strptime(date, "%d/%m/%Y").date()
    point = float(x), float(y)
    if not site or water != "Venezia" or day.year not in years or not all(math.isfinite(v) and v > 0 for v in point):
        raise ValueError("invalid site or date")
    return site, day, point


def capture(folder):
    receipts = checked(folder, "fetch.jsonl")
    results = {}
    for name, (prefix, slug) in PRODUCTS.items():
        p = f"{name}.json"
        assert receipts[p]["url"] == PORTAL + "api/3/action/package_show?id=" + CATALOGUE + slug
        page = read(folder / p)
        package = page["result"]
        assert page["success"] and package["name"] == CATALOGUE + slug
        sources = {}
        for item in package["resources"]:
            period = item["name"].strip()
            if period == "2026":
                continue
            assert item["format"] == "CSV"
            filename = prefix + period.replace("-", "") + ".csv"
            # The fish catalogue advertises a staging host. Verify identical resource paths on production.
            canonical = item["url"].replace("https://opendata-test.arpa.", "https://opendata.arpa.")
            assert canonical.startswith(PORTAL) and receipts[filename]["url"] == canonical
            fields, _ = table(folder / filename)
            sources[filename] = dict(fields, coverage=period, advertised=item["url"])
        results[prefix] = dict(license=package["license_title"], id=package["id"], files=sources)
    return dict(receipts=receipts, products=results)


def check(record):
    probe, fish = [record["products"][k]["files"] for k in ("probe", "fish")]
    assert set(probe) == {f"probe{y}.csv" for y in range(2011, 2026)}
    assert set(fish) == {f"fish{y}.csv" for y in ("2011", "2014", "20182019", "2021", "2024")}
    for year in range(2018, 2026):
        h = probe[f"probe{year}.csv"]["header"]
        assert len(h) == 14 and h[4:8] == ["Data", "Orario", "Profondita' (m)", "Temperatura acqua (gradi C.)"]
        assert h[9] == "Salinità (psu)"
    for y in ("2011", "2014"):
        fields = fish[f"fish{y}.csv"]["header"]
        assert all(s in fields for s in SPECIES[:2]) and SPECIES[-1] not in fields
    for y in ("20182019", "2021", "2024"):
        fields = fish[f"fish{y}.csv"]["header"]
        assert fields[5:10] == ["Superficie campionata (m2)", "Stagione", "Replica", "Specie", "N. individui"]


if __name__ == "__main__":
    dest = HERE / "inventory.json"
    result = capture(Path(sys.argv[1])) if len(sys.argv) == 2 else read(dest)
    check(result)
    save(dest, result)
    print("Checked", len(result["receipts"]), "receipts")
