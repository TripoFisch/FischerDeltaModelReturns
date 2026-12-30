"""Get fixed station coordinates and a matched, explicit GFS cycle for each site."""

import json
import time
import math
from urllib.parse import urlencode, urlsplit, parse_qsl
from availability import HERE, ISSUES, cycle, fetch, stamp
from single import single, SERVICE, NAMES, UNITS

STATIONS = ["KSAC", "KSCK", "KSUU"]


def station(code):
    url = "https://api.weather.gov/stations/" + code
    raw = fetch(url, code + ".geojson")
    item = json.loads(raw)
    assert (
        item["properties"]["stationIdentifier"] == code
        and item["geometry"]["type"] == "Point"
    )
    lon, lat = item["geometry"]["coordinates"][:2]
    return dict(name=code, url=url, lon=lon, lat=lat, sha256=stamp(raw))


def locations(origin, sites):
    original, point_url, _ = single(origin)
    query = dict(parse_qsl(urlsplit(point_url).query))
    query.update(
        elevation="nan,nan,nan",
        latitude=",".join(str(s["lat"]) for s in sites),
        longitude=",".join(str(s["lon"]) for s in sites),
    )
    url = SERVICE + "?" + urlencode(query)
    from urllib.error import HTTPError

    try:
        bundle = fetch(url, f"{cycle(origin):%Y%m%d%H}-sites.json")
    except HTTPError as e:
        raise RuntimeError(e.read(250)) from None
    data = json.loads(bundle)
    check = []
    for site, response in zip(sites, data, strict=True):
        assert (
            response["utc_offset_seconds"] == 0
            and response["hourly"]["time"] == original["hourly"]["time"]
        )
        assert all(response["hourly_units"][k] == UNITS[k] for k in NAMES)
        lat, lon = response["latitude"], response["longitude"]
        assert abs(site["lat"] - lat) < 0.07 and abs(site["lon"] - lon) < 0.07
        offset = math.hypot((site["lat"] - lat) * 111, (site["lon"] - lon) * 87.7)
        check.append(dict(code=site["name"], lat=lat, lon=lon, offset_km=offset))
    return data, dict(
        query=url, sha256=stamp(bundle), locations=check, issue=origin.isoformat()
    )


if __name__ == "__main__":
    sites = [station(code) for code in STATIONS]
    print(sites, flush=True)
    meta = []
    for origin in ISSUES:
        _, receipt = locations(origin, sites)
        print(origin, receipt["sha256"], flush=True)
        meta.append(receipt)
        time.sleep(0.4)
    (HERE / "sites.json").write_text(
        json.dumps(dict(stations=sites, sources=meta), indent=2) + "\n"
    )
