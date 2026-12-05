"""Acquire only absent declared public Stage IV days; preserve download receipts."""
import argparse
import hashlib
import json
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path


def main(directory, plan_path):
    plan = json.loads(plan_path.read_text())
    start = datetime.fromisoformat(plan["stage_iv_first_end"])
    stop = datetime.fromisoformat(plan["stage_iv_last_end"])
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    current = start
    while current <= stop:
        name = f"nws_precip_1day_{current:%Y%m%d}_conus.nc"
        path = directory / name
        url = f"https://water.noaa.gov/resources/downloads/precip/stageIV/{current:%Y/%m/%d}/{name}"
        if not path.exists():
            try:
                with urllib.request.urlopen(url, timeout=120) as response:
                    raw = response.read()
                if not raw.startswith(b"\x89HDF"):
                    raise ValueError("not a netCDF4/HDF5 precipitation file")
                path.write_bytes(raw)
                receipt = {"url": url, "fetched_at": datetime.now(UTC).isoformat(),
                           "sha256": hashlib.sha256(raw).hexdigest()}
                path.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2))
            except (OSError, ValueError) as error:
                records.append({"url": url, "failure": str(error)})
                current += timedelta(days=1)
                continue
        records.append({"url": url, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "filename": name})
        current += timedelta(days=1)
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("plan.json"))
    args = parser.parse_args()
    main(args.directory, args.plan)
