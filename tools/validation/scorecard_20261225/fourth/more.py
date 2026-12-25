"""Additional forcing and withheld inputs for the two-depth station."""

from datetime import datetime, timedelta

from collect import (
    BAY,
    DATA,
    URL,
    ThreadPoolExecutor,
    download,
    json,
    subprocess,
    urllib,
    usgs,
)

ADDITIONAL = {
    "winter": ("2025-01-05", "2025-01-23"),
    "summer": ("2025-07-01", "2025-07-19"),
}


def jobs():
    for key, (a, b) in {**BAY, **ADDITIONAL}.items():
        for s in (
            "11447650",
            "11453000",
            "11303500",
            "11455420",
            "11337190",
            "11455820",
            "11455780",
        ):
            yield (
                key + s,
                usgs(
                    s,
                    "continuous",
                    parameter_code=(
                        "00095" if s in ["11455820", "11455780"] else "00060"
                    ),
                    time=a + "T00:00:00Z/" + b + "T00:00:00Z",
                ),
                None,
            )
        for s in ("9415144", "9414290", "9415102"):
            for p in ("water_level", "predictions"):
                yield (
                    key + s + p,
                    URL
                    + "?"
                    + urllib.parse.urlencode(
                        {
                            "product": p,
                            "begin_date": a.replace("-", ""),
                            "end_date": b.replace("-", ""),
                            "station": s,
                            "units": "metric",
                            "time_zone": "gmt",
                            "application": "Sturgeon",
                            "datum": "NAVD",
                            "format": "json",
                        }
                    ),
                    None,
                )
        yield (
            key + "MAL",
            "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
            + urllib.parse.urlencode(
                {
                    "Stations": "MAL",
                    "SensorNums": 100,
                    "dur_code": "E",
                    "Start": (datetime.fromisoformat(a) - timedelta(days=1))
                    .date()
                    .isoformat(),
                    "End": b,
                }
            ),
            None,
        )


def fetch(job):
    k, url, _ = job
    if k.endswith("MAL"):
        path = DATA / (k + ".json")
        if path.exists():
            return
        r = subprocess.run(
            ["curl", "-fsSL", "--max-time", "40", "--retry", "1", url],
            capture_output=True,
        )
        if r.returncode or not r.stdout.startswith(b"["):
            print(k, "unavailable", r.stderr[:80])
            return
        if len(json.loads(r.stdout)) > 100:
            path.write_bytes(r.stdout)
        print(k, len(r.stdout))
    else:
        download(job)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, jobs()))
