"""Archive the declared primary CDEC salinity records without screening them."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def requests(plan):
    result = []
    for station in sorted({x[0] for x in plan["series"]}):
        result.append((station + "-metadata", "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=" + station, "html"))
    for station, sensor, duration in plan["series"]:
        for start, end in plan["periods_cdec_pst"]:
            query = urllib.parse.urlencode({"Stations": station, "SensorNums": sensor, "dur_code": duration, "Start": start, "End": end})
            name = f"{station}-{sensor}-{duration}-{start}-{end}"
            result.append((name, "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?" + query, "json"))
    return result


def fetch(item, out):
    name, url, extension = item
    receipt = {"name": name, "url": url, "started_utc": datetime.now(timezone.utc).isoformat()}
    request = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-science-audit/1.0"})
    data = None
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = response.read(32_000_001)
            receipt.update(status=response.status, content_type=response.headers.get("Content-Type"),
                           source_last_modified=response.headers.get("Last-Modified"))
        if len(data) > 32_000_000:
            raise ValueError("bounded response exceeded32MB; truncated bytes must not be used")
        if extension == "json":
            rows = json.loads(data)
            if not isinstance(rows, list):
                raise ValueError("expected a CDEC row list")
            receipt["rows"] = len(rows)
    except urllib.error.HTTPError as error:
        data = error.read(65_536)
        receipt.update(status=error.code, error=str(error), response_is_error=True)
    except (OSError, ValueError) as error:
        receipt["error"] = str(error)
    if data is not None:
        filename = name + "." + extension
        (out / filename).write_bytes(data)
        receipt.update(file=filename, sha256=sha(data), bytes=len(data))
    receipt["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (out / (name + ".receipt.json")).write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    plan_bytes = (HERE / "plan.json").read_bytes()
    plan = json.loads(plan_bytes)
    declaration = {"plan": plan, "plan_sha256": sha(plan_bytes), "fetch_sha256": sha(Path(__file__).read_bytes()),
                   "declared_at_utc": datetime.now(timezone.utc).isoformat()}
    (args.out / "declaration.json").write_text(json.dumps(declaration, indent=2) + "\n")
    with ThreadPoolExecutor(max_workers=2) as pool:
        receipts = list(pool.map(lambda item: fetch(item, args.out), requests(plan)))
    (args.out / "manifest.json").write_text(json.dumps(receipts, indent=2) + "\n")
    print(json.dumps({"requests": len(receipts), "failures": sum("error" in r for r in receipts),
                      "row_counts": {r["name"]: r.get("rows") for r in receipts if "rows" in r}}))


if __name__ == "__main__":
    main()
