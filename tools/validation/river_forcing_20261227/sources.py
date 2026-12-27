"""Check archived NOAA metadata and exercise the river adapter in temporary storage."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))
from fdmr_adapters import nwrfc, nwps  # noqa: E402
from fdmr_runner import forecast  # noqa: E402

SITES = {"SLMO3": "14191000", "MCMO3": "14194150", "NEBO3": "14197900",
         "CANO3": "14200000", "AURO3": "14202000", "WSLO3": "14207500"}


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


def collect(raw):
    manifest = {r["name"]: r for r in map(json.loads, (raw / "fetch.jsonl").read_bytes().splitlines())}
    receipts = {}

    def read(file, url=None):
        body = (raw / file).read_bytes()
        entry = manifest[file]
        assert not url or entry["url"] == url
        assert entry["sha256"] == hashlib.sha256(body).hexdigest()
        receipts[file] = {k: entry[k] for k in ("url", "sha256", "retrieved")}
        return body

    checks = {}
    with tempfile.TemporaryDirectory() as temp:
        store = SimpleNamespace(folder=Path(temp))
        for lid, site in SITES.items():
            url = nwps.gauge_url(lid)
            meta = json.loads(read(lid + ".json", url))
            fc = json.loads(read(lid + "-fc.json", url + "/stageflow/forecast"))
            now = max(receipts[lid + suffix]["retrieved"] for suffix in (".json", "-fc.json"))
            spec = {"source": "nwrfc", "point": lid}
            row = checks[lid] = dict(expected=site, confirmed=meta["usgsId"], captured=utc(now), count=len(fc["data"]))
            if fc["data"] and meta["usgsId"] == site:
                issue = nwrfc.archive(store.folder, lid, site, dict(metadata=meta, forecast=fc, captured=now))
                row.update(issued=utc(issue.issued), generated=utc(issue.generated),
                           first=utc(issue.points[0][0]), last=utc(issue.points[-1][0]),
                           future=sum(t > now for t, _ in issue.points),
                           remaining_hours=round((issue.points[-1][0] - now) / 3600, 2))
            t0 = now // 3600 * 3600
            n = 14 * 24 + 1
            for mode in (True, False):
                grid, who = forecast.river_forecast(store, spec, site, t0, 3600, n, now, t0 + 14 * 86400, mode)
                if not fc["data"]:
                    assert (grid, who) == (None, None)
                    continue
                assert who and grid[-1] is None
                for t, v in issue.points:
                    if t >= t0:
                        assert grid[(t - t0) // 3600] == v
                assert nwrfc.latest(store.folder, lid, site, now - 1) is None
                assert nwrfc.latest(store.folder, lid, site, now + 86400) is None
                row["hours_on_grid_after_receipt"] = sum(v is not None for v in grid[1:])
    for filename in ("BONO3.xml", "BONO3-QR.xml", "NEBO3-QR.xml"):
        tree = ET.fromstring(read(filename))
        checks[filename] = {key: len(tree.findall(f".//{{*}}forecastValue/{{*}}{key}"))
                            for key in ("inflow", "discharge")}
    for file in ("hml.csv", "dates.txt", "rvf.txt", "products.txt"):
        read(file)
    return dict(checked=checks, receipts=receipts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    results = collect(args.raw)
    with args.output.open("x", encoding="utf8") as out:
        json.dump(results, out, indent=2)
        out.write("\n")
    print(json.dumps(results["checked"], indent=2))
