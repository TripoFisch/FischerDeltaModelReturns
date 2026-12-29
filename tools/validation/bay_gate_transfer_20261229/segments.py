"""Small CDEC 2023 subdaily and daily windows. Stop on errors."""
from acquire import Path, Request, UTC, datetime, digest, json, time, urlencode, urlopen

URL = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
MONTHS = {"July": ("2023-06-30", "2023-08-02"),
          "February": ("2023-01-31", "2023-03-02")}
FEEDS = {"H": ("HRO", "70"), "D": ("HRO,CLC", "70,76"), "E": ("WCI,ORI", "20,1")}


def get():
    ledger = {}
    for month, (start, end) in MONTHS.items():
        for freq, (sites, parameters) in FEEDS.items():
            name = month + "-" + freq + ".json"
            target = Path("raw") / name
            if target.exists():
                raise FileExistsError(name)
            url = URL + urlencode(dict(Stations=sites, SensorNums=parameters,
                                       dur_code=freq, Start=start, End=end))
            rec = ledger[name] = dict(url=url, requested=datetime.now(UTC).isoformat())
            with urlopen(Request(url, headers={"User-Agent": "Sturgeon gate transfer/1"}),
                         timeout=30) as f:
                data = f.read(4_000_001)
                assert len(data) <= 4_000_000
                rows = json.loads(data)
                target.write_bytes(data)
                rec.update(sha256=digest(data), rows=len(rows), size=len(data))
                print(name, len(rows), rows[:1])
            Path("feeds.json").write_text(json.dumps(ledger, indent=2) + "\n")
            time.sleep(5)


if __name__ == "__main__":
    get()
