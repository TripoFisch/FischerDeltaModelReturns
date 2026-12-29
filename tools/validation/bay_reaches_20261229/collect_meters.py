"""Collect only public continuous USGS discharge and source flags for the registered dates."""

from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
from datetime import date, timedelta
import hashlib, json, time, sys, os, tomllib
from pathlib import Path

OUT = Path(os.environ["SCR"]) / "discharge"
CONFIG = Path(os.environ["ROOT"]) / "regions/sf-bay-delta/dsm2.toml"
SITES = {
    s["site"]: s["name"]
    for s in tomllib.loads(CONFIG.read_text())["net_checks"]
    if s["source"] == "usgs"
}
assert len(SITES) == 11
SITES.update({"11447650": "Freeport", "11425500": "Verona"})


def get(site, x, y):
    span = x.isoformat() + "T00:00:00Z/" + y.isoformat() + "T00:00:00Z"
    q = urlencode(
        dict(
            monitoring_location_id="USGS-" + site,
            parameter_code="00060",
            datetime=span,
            limit=5000,
            f="json",
        )
    )
    url = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?" + q
    p = OUT / (site + "_" + x.isoformat() + ".json")
    if not p.exists():
        for iteration in range(3):
            try:
                req = Request(
                    url,
                    headers={
                        "Accept": "application/geo+json, application/json",
                        "User-Agent": "Sturgeon/2.1.3 historical-research",
                    },
                )
                with urlopen(req, timeout=60) as r:
                    data = r.read(14000000)
                    print(
                        "API quota",
                        r.headers.get("X-RateLimit-Limit"),
                        r.headers.get("X-RateLimit-Remaining"),
                        flush=True,
                    )
                if len(data) < 14000000:
                    break
                raise ValueError("unexpected size")
            except HTTPError as e:
                if e.code == 429:
                    raise SystemExit(
                        "USGS rate limit, retain inputs and wait for later quota"
                    )
                if e.code in (400, 403, 404) or iteration == 2:
                    raise
                time.sleep(6 * 2**iteration)
        time.sleep(1.8)
    else:
        data = p.read_bytes()
    z = json.loads(data)
    assert not any(e["rel"] == "next" for e in z["links"])
    assert len(z["features"]) == z["numberReturned"]
    for f in z["features"]:
        a = f["properties"]
        assert (
            a["parameter_code"] == "00060"
            and a["monitoring_location_id"] == "USGS-" + site
            and a["unit_of_measure"] == "ft^3/s"
        )
    if not p.exists():
        p.write_bytes(data)
    return dict(
        url=url,
        file=p.name,
        sha256=hashlib.sha256(data).hexdigest(),
        rows=z["numberReturned"],
    )


def call(year):
    assert year in (2026, 2024)
    OUT.mkdir(exist_ok=True, parents=True)
    a, b = (
        (date(2026, 6, 20), date(2026, 12, 4))
        if year == 2026
        else (date(2024, 1, 1), date(2024, 9, 16))
    )
    file = Path("discharge-archive-" + str(year) + ".json")
    result = {}
    stop = int(os.getenv("STOPAFTER", "300"))
    count = 0
    for site in SITES:
        key = result[site] = dict(name=SITES[site], sources=[])
        start = a
        while start < b:
            end = min(b, start + timedelta(days=45))
            if not (OUT / (site + "_" + start.isoformat() + ".json")).exists():
                if count >= stop:
                    return
                count += 1
            try:
                d = get(site, start, end)
            except Exception as er:
                d = dict(
                    start=str(start), missing=type(er).__name__ + " " + str(er)[:95]
                )
            key["sources"].append(d)
            start = end
        file.write_text(json.dumps(result, indent=2) + "\n")
        print(
            site,
            sum(z.get("rows", 0) for z in key["sources"]),
            [z.get("missing") for z in key["sources"] if "missing" in z][:1],
            flush=True,
        )


if __name__ == "__main__":
    call(int(sys.argv[1]))
