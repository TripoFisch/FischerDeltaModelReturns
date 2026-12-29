"""Station inventories, no new time series."""
from acquire import HTTPError, Path, Request, UTC, datetime, digest, json, time, urlopen

META = ("https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/"
        "items?monitoring_location_id=USGS-011058798&limit=100&f=json")
STATIONS = ["WCI", "ORI", "CLC", "GCT", "OAD", "OBD", "TRP", "HRO"]
CDEC = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="


def collect():
    ledger = {}
    for name, url in [("usgs.json", META)] + [(k + ".html", CDEC+k) for k in STATIONS]:
        target = Path("raw") / name
        if target.exists():
            raise FileExistsError(name)
        r = ledger[name] = dict(url=url, requested=datetime.now(UTC).isoformat())
        try:
            with urlopen(Request(url, headers={"User-Agent": "Sturgeon research gate transfer/1"}),
                         timeout=18) as f:
                content = f.read(500_001)
                if len(content) > 500_000:
                    raise ValueError("Unexpected source length")
                r.update(status=f.status, sha256=digest(content), size=len(content))
                target.write_bytes(content)
        except HTTPError as e:
            r["status"] = e.code
            if e.code == 429 or e.code == 403:
                break
        finally:
            Path("inventory.json").write_text(json.dumps(ledger, indent=2) + "\n")
        print(name, r["status"], r.get("size", 0))
        time.sleep(4)


if __name__ == "__main__":
    collect()
