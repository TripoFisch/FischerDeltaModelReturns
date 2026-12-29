"""Recent case queries. Archived CDEC and USGS measurements only."""
from acquire import USGS, Path, Request, UTC, datetime, digest, json, time, urlencode, urlopen
from metadata import CDEC
from segments import URL

RANGES = {"July": ("2026-06-30", "2026-08-02"), "November": ("2026-10-31", "2026-12-02")}


def urls():
    yield "GLE.html", CDEC + "GLE"
    for month, (a, b) in RANGES.items():
        yield month + "-stage.json", USGS + urlencode(dict(
            monitoring_location_id="USGS-11313240", parameter_code="63160",
            datetime=a+"T00:00:00Z/"+b+"T00:00:00Z", limit=5000, f="json"))
        for d, sites, probes in [("H", "HRO", "70"), ("D", "HRO,CLC", "70,76"),
                                  ("E", "WCI,ORI", "20,1"), ("E", "GLE,GCT", "20,1")]:
            label = "extra" if sites == "GLE,GCT" else d
            yield month + "-" + label + ".json", URL + urlencode(dict(
                Stations=sites, SensorNums=probes, dur_code=d, Start=a, End=b))


if __name__ == "__main__":
    root = Path("recent")
    root.mkdir(exist_ok=True)
    ledger = {}
    for name, url in urls():
        path = root / name
        if path.exists():
            raise FileExistsError(name)
        rec = ledger[name] = dict(url=url, requested=datetime.now(UTC).isoformat())
        with urlopen(Request(url, headers={"User-Agent": "Sturgeon gate transfer/1"}),
                     timeout=30) as f:
            content = f.read(4_000_001)
            assert len(content) < 4_000_001
            path.write_bytes(content)
            rec.update(sha256=digest(content), size=len(content))
            if name.endswith(".json"):
                doc = json.loads(content)
                rec["rows"] = len(doc["features"] if isinstance(doc, dict) else doc)
            print(name, rec.get("rows", "-"))
        Path("recent.json").write_text(json.dumps(ledger, indent=2) + "\n")
        time.sleep(5)
