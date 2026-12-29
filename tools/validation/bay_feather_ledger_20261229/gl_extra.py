"""Additional registered daily, hourly, event and archive views."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path

from of_fetch import fetch, spec

from gl_source import CACHE, HERE, YEARS, digest, read, save

RAW = Path(os.environ["SCR"])
PLANS = {
    "checks-plan.md": "e7475191ffb37564f53115a71444e413096c990e0c122d754e07d10f9300feb0",
    "forecast-plan.md": "42b14df6f15b283c0567db2ab12da85d767fe95eb7dc376f48cba00e325cb2c9",
    "fresh-plan.md": "cd8e78703f614c7e4cb9adfc342a7724b6a7ead9e28b86402a906b4432db178c",
    "frozen-plan.md": "648ffa5ac5efab3609e4890fead99344ccf988e996c3a4be8cc8649c66a0d976",
    "jump-plan.md": "e20d3497bc8a5664ee6829cfec7a94b835d643e92a7a4d8da3b101da4c1aa98d",
    "lineage-plan.md": "bd865beb3688a7a2309103472d184f9785a614c656da778c6d6eefe1a5774150",
    "operations-plan.md": "340f203c5864b222d0f5251a72b46227f7cfbcf99700fcc98d4a03260bc28181",
    "routing-plan.md": "c075a411391891f5f1dd71a0529b9fcd4bd16a5740592418e6ab95e3f883d0da",
    "sources-plan.md": "94edebab5ab42d97ce8c7bf4231e6dd3b5bfac096f81a786c8e420966963c770",
    "stage-plan.md": "8a301d3287b938fdacaef49174db6e06f304b4252f03e910ed3db0e6833df83e",
}
QUERY = "req/JSONDataServlet"


def urls():
    d = {
        f"daily-{year}": spec(
            QUERY,
            {
                "Stations": "THA,GRL",
                "SensorNums": "85,41",
                "dur_code": "D",
                "Start": f"{year}-05-12",
                "End": f"{year}-07-31",
            },
        )
        for year in YEARS
    }

    def request(group, sensors, dur):
        return spec(
            QUERY,
            {
                "Stations": group,
                "SensorNums": sensors,
                "dur_code": dur,
                "Start": "2026-06-01",
                "End": "2026-06-30",
            },
        )

    d["hour-2026"] = request("GRL", "1,20", "H")
    d["power-2026"] = request("GRL", "14", "E")
    d["release-2023"] = spec(
        "req/CSVDataServlet",
        {
            "Stations": "THA",
            "SensorNums": "85",
            "dur_code": "H",
            "Start": "2023-06-01",
            "End": "2023-06-30",
        },
    )
    return d


def pre():
    assert not (HERE / "pre.json").exists() and not any(RAW.iterdir())
    names = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    save("pre", {"files": names, "host_plans": PLANS, "queries": urls()})


def check():
    doc = read("pre")
    assert doc["host_plans"] == PLANS and doc["queries"] == urls()
    for k, h in doc["files"].items():
        from gl_fix import verify_file

        verify_file(k, h)


def collect():
    check()
    for k, u in urls().items():
        item = fetch(k, u, 950000)
        print(k, item["status"], item["bytes"], flush=True)


def receipts():
    result = {}
    for k, u in urls().items():
        p = RAW / (k + ".bin")
        item = json.loads(p.with_suffix(".receipt").read_bytes())
        assert (
            item["status"] == 200
            and item["url"] == u
            and item["bytes"] == p.stat().st_size
        )
        assert item["sha256"] == sha256(p.read_bytes()).hexdigest()
        result[k] = item
    for station in ("GRL", "THA"):
        p = CACHE["BIOCACHE"] / ("station-" + station + ".bin")
        item = json.loads(p.with_suffix(".receipt").read_bytes())
        # The station-page receipts precede HTTP-status recording.
        assert item["url"].endswith("staMeta?station_id=" + station)
        assert item["bytes"] == p.stat().st_size and item["sha256"] == digest(p)
        result[station] = item
    return result


if __name__ == "__main__":
    {f.__name__: f for f in (pre, check, collect)}[sys.argv[1]]()
