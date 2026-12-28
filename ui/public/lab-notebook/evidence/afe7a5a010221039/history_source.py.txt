"""Read only the two historical research snapshots. Never open an operational database."""

import csv
import datetime as dt
import hashlib
import json
import sqlite3
from pathlib import Path


def extract(root, output):
    directory = root / "research/river-components-20261204/jobs"
    (april,) = directory.glob("*/input/inputs/data/cdec_observations.sqlite")
    files = {"april": april, "november": root / "salinity/nov19-frozen/gauges.sqlite"}
    receipt = {}
    with (output / "history.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["period", "site", "parameter", "time", "value", "unit"])
        for key, path in files.items():
            bounds = (
                ("2026-04-01T07:00", "2026-04-26T07:00")
                if key == "april"
                else ("2026-11-01T00:00", "2026-12-05T00:00")
            )
            ts = [
                dt.datetime.fromisoformat(x).replace(tzinfo=dt.UTC).timestamp()
                for x in bounds
            ]
            before = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
            con = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
            print(key, [r[1] for r in con.execute("pragma table_info(series)")])
            for site in ["GRL", "THA", "FSB", "SUT", "SSS", "SDC", "FPT", "11447650"]:
                param = "regulated_release" if site == "THA" else "discharge"
                source = "usgs" if site == "11447650" else "cdec"
                data = con.execute(
                    "select o.t,o.value,s.unit from obs o join series s on o.series_id=s.id where s.source=? and s.site=? and s.parameter=? and o.t>=? and o.t<? and o.value is not null order by o.t",
                    (source, site, param, *ts),
                ).fetchall()
                if not data:
                    continue
                units = {r[2] for r in data}
                print(site, len(data), data[0][0], data[-1][0], units)
                assert units == {"m3/s"}
                writer.writerows((key, site, param, *r) for r in data)
            con.close()
            assert before == hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
            receipt[key] = {
                "sha256": before,
                "utc_bounds": bounds,
                "origin": "river-components-20261204"
                if key == "april"
                else "nov19-frozen",
            }
    (output / "history-source.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    import sys

    extract(Path(sys.argv[1]), Path(sys.argv[2]))
