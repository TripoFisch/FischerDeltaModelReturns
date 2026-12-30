"""Public east-Delta incident metadata and Benson Ferry hourlies only."""

from datetime import datetime
import csv
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

from imagery import HERE, digest

BASE = "https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?"
STATION = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=BEN"
CREST = "https://www.cnrfc.noaa.gov/mobile/riverImage.php?id=THTC1&type=Obs"
BREAKS = (
    "https://utility.arcgis.com/usrsvcs/servers/2789eded174c4a89a381b97cd6c3b57e"
    "/rest/services/InlandWaters/i12_Levee_Breaks_Historic/MapServer/0/query?"
)
BEN = (-121.440086, 38.255138)
CORRECTION_FT = -0.75
source = Path(sys.argv[1])
provenance = {}


def request(name, url):
    path = source / name
    if not path.exists():
        with urlopen(url, timeout=45) as f:
            data = f.read(800_000)
            assert len(data) < 800_000
            path.write_bytes(data)
    provenance[name] = dict(url=url, sha256=digest(path))
    return path.read_text()


def stations():
    station = request("cdec.source", STATION)
    crest = request("cnrfc.source", CREST)
    assert "38.255138" in station and "-121.440086" in station
    assert "18.32" in crest and "Feb 18, 1986" in crest and "-0.75 ft" in crest
    query = dict(
        geometry="-121.505,38.19,-121.39,38.27",
        geometryType="esriGeometryEnvelope",
        inSR=4326,
        outSR=4326,
        outFields="*",
        f="geojson",
    )
    breaks = json.loads(request("breaks.json", BREAKS + urlencode(query)))
    failures = [
        f
        for f in breaks["features"]
        if f["properties"]["Year"] == 1986
        and f["properties"]["Reclamation_District"] == 348
    ]
    assert len(failures) == 1
    slip = failures[0]
    assert slip["properties"]["Break_Type"] == "land side slip"
    out = dict(
        incident=slip["id"],
        location=slip["geometry"]["coordinates"],
        district=348,
        station=BEN,
        historical_peak_ft=18.32,
        offset_ft=CORRECTION_FT,
        sources=provenance,
        hourly=[],
        missing=0,
        rows={},
        invalid=0,
    )
    for interval in ("D", "E", "H"):
        url = (
            BASE
            + f"Stations=BEN&SensorNums=1&dur_code={interval}&Start=1986-02-10&End=1986-05-31"
        )
        values = list(csv.DictReader(request(interval + ".source", url).splitlines()))
        out["rows"][interval] = len(values)
        if interval != "H":
            continue
        seen = set()
        for row in values:
            key = row["DATE TIME"]
            assert (
                key not in seen
                and row["UNITS"] == "FEET"
                and row["STATION_ID"] == "BEN"
            )
            seen.add(key)
            try:
                z = float(row["VALUE"])
            except ValueError:
                out["missing"] += 1
                continue
            if (
                row["DATA_FLAG"].strip()
                or not -10.0 < z < 40.0
                or key != row["OBS DATE"]
            ):
                out["invalid"] += 1
                continue
            t = datetime.strptime(key, "%Y%m%d %H%M")
            out["hourly"].append((t, z))
    return out


if __name__ == "__main__":
    record = stations()
    vals = record.pop("hourly")
    record["valid"] = len(vals)
    peak = max(vals, key=lambda e: e[1])
    record["hourly_peak"] = [peak[0].isoformat(), peak[1]]
    record["days"] = {}
    for day in [
        "1986-02-18",
        "1986-02-20",
        "1986-03-14",
        "1986-03-21",
        "1986-04-22",
        "1986-05-24",
    ]:
        f = [v for t, v in vals if t.date().isoformat() == day]
        record["days"][day] = dict(
            good=len(f), low_ft=min(f, default=None), high_ft=max(f, default=None)
        )
    print(record["days"], record["valid"], record["hourly_peak"])
    (HERE / "stations.json").write_text(
        json.dumps(record, indent=2, allow_nan=False) + "\n"
    )
