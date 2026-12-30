"""Check the local stage reference against a stated zero, independent of water pixels."""

import re
import sys
from pyproj import Geod
from sources216 import CACHE, read, digest, report
from cdec216 import URL, lookup
from ncat216 import query, request, location


def run():
    station = read(CACHE / "site.json")["properties"]
    assert station["vertical_datum"] == "NAVD88"
    assert station["monitoring_location_name"] == "YOLO BYPASS NR WOODLAND CA"
    assert station["altitude"] == -1.46 and station["altitude_accuracy"] == 0.26
    text = " ".join(lookup().split())
    assert "YOLO BYPASS NEAR WOODLAND" in text and "Station ID YBY" in text
    assert "Operator USBR/USGS" in text
    x, y = location()
    m = re.search(r"Latitude ([-\d.]+). Longitude ([-\d.]+)", text)
    cy, cx = map(float, m.groups())
    assert "-3.41' NGVD 29 0.0'" in text and "Zero Datum Adj To NGVD" in text
    county = read(CACHE / "network-station.geojson")["features"]
    assert len(county) == 1 and county[0]["properties"] == {
        "Name": "YBY",
        "Type": "CDEC",
    }
    a, b = county[0]["geometry"]["coordinates"][:2]
    geod = Geod(ellps="GRS80")
    length = lambda u, v: geod.inv(x, y, u, v)[2]
    zero = -3.41 * 0.3048
    cases = dict(
        usgs=(x, y, zero),
        cdec=(cx, cy, zero),
        survey_foot=(x, y, -3.41 * 1200 / 3937),
        round_low=(x, y, zero - 0.005 * 0.3048),
        round_high=(x, y, zero + 0.005 * 0.3048),
    )
    results = {}
    for name, (lon, lat, h) in cases.items():
        raw, proof = request(
            query(lon, lat, h), "zero" if name == "usgs" else "zero-" + name
        )
        assert raw["srcVertDatum"] == "NGVD29" and raw["destVertDatum"] == "NAVD88"
        assert raw["vertconVersion"] == "3.0"
        assert abs(float(raw["srcOrthoht"]) - h) < 0.00051
        assert (
            max(abs(float(raw["srcLat"]) - lat), abs(float(raw["srcLon"]) - lon)) < 1e-7
        )
        results[name] = dict(
            proof,
            converted_m=float(raw["destOrthoht"]),
            sigma_m=float(raw["sigOrthoht"]),
            input_m=h,
        )
    z = results["usgs"]["converted_m"]
    back, proof = request(query(x, y, z, True), "zero-inverse")
    assert (
        back["srcVertDatum"] == "NAVD88"
        and back["destVertDatum"] == "NGVD29"
        and back["vertconVersion"] == "3.0"
    )
    reverse = float(back["destOrthoht"]) - zero
    assert abs(reverse) < 0.0011
    residual = z - station["altitude"] * 0.3048
    return dict(
        source=URL,
        static_page_sha256=digest(CACHE / "station-YBY.html"),
        usgs_sha256=digest(CACHE / "site.json"),
        county_sha256=digest(CACHE / "network-station.geojson"),
        county_distance_m=length(a, b),
        cdec_distance_m=length(cx, cy),
        agency="USBR/USGS",
        reference_ft=-3.41,
        vertical="NGVD29",
        unit_m=0.3048,
        VERTCON="3.0",
        forward=results,
        inverse=proof,
        reverse_error_m=reverse,
        conditional_usgs_m=station["altitude"] * 0.3048,
        conditional_usgs_accuracy_m=station["altitude_accuracy"] * 0.3048,
        residual_m=residual,
        consistent=abs(residual)
        < station["altitude_accuracy"] * 0.3048 + results["usgs"]["sigma_m"],
        historical_zero_verified=False,
    )


if __name__ == "__main__":
    data = run()
    print(
        data["county_distance_m"],
        data["cdec_distance_m"],
        data["residual_m"],
        data["reverse_error_m"],
    )
    print({k: v["converted_m"] for k, v in data["forward"].items()})
    if "fetch" not in sys.argv:
        report(data, "reference")
