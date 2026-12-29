"""Public CDEC station readings. Separate earlier and scoring endpoints."""

from datetime import datetime
from urllib.parse import urlencode
from marsh import PACIFIC, sha
from fetch_labels import field, receipts
from sherman import save, SCR
import json


def main():
    folder = SCR / "september"
    folder.mkdir(exist_ok=True)
    origin, end = 1789718400, 1790928000
    hashes = {}

    def fmt(k):
        return datetime.fromtimestamp(k, PACIFIC).strftime("%Y-%m-%dT%H:%M")

    for tag, a, b in [("prior", origin - 8 * 86400, origin), ("check", origin, end)]:
        for dur in ("E", "H"):
            args = dict(
                Stations="SNC,CYG",
                SensorNums="100",
                dur_code=dur,
                Start=fmt(a),
                End=fmt(b),
            )
            path = folder / (tag + "-" + dur + ".json")
            raw = field(
                path,
                "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
                + urlencode(args, safe=","),
            )
            if not raw:
                raise RuntimeError("CDEC request failed, stopped")
            rows = json.loads(raw)
            assert rows and all(
                d["stationId"] in ("SNC", "CYG")
                and d["SENSOR_NUM"] == 100
                and d["durCode"] == dur
                for d in rows
            )
            hashes[path.name] = dict(count=len(rows), digest=sha(path))
            print(tag, dur, len(rows))
    save("september-sensors.json", dict(urls=receipts, files=hashes))


if __name__ == "__main__":
    main()
