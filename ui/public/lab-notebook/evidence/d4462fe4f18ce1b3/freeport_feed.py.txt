"""Historical CDEC upstream check with original FPT units and clock."""

from thermal_memory import inputs, ISSUES, H, put, HERE
from fdmr_adapters.cdec import to_utc, SENSORS
import json
import hashlib
from pathlib import Path
import os
import numpy as np

URL = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?Stations=FPT&SensorNums=25&dur_code=E&Start=2026-07-13&End=2026-07-18"


def run():
    body = Path(os.environ["RESEARCH"] + "/input/cdec-fpt.json").read_bytes()
    rows = json.loads(body)
    data = inputs()[1]["FPT"]
    t = ISSUES[14]
    issue = set(t + np.arange(-11, 6) * H)
    sensor = SENSORS["water_temperature"]
    archive = dict(data[:, :2])
    groups = {"other": [], "event": []}
    flags = {}
    for row in rows:
        if row["value"] is None:
            continue
        stamp = to_utc(row["date"])
        if stamp not in archive:
            continue
        value = sensor.convert[row["units"]](row["value"])
        key = "event" if stamp in issue else "other"
        groups[key].append((stamp, value, archive[stamp]))
        flags.setdefault(key, set()).add(row["dataFlag"])
    verified = {}
    for key, pairs in groups.items():
        a = np.array(pairs)
        verified[key] = dict(
            n=len(a),
            incoming=[a[:, 1].min(), a[:, 1].max()],
            flags=sorted(flags[key]),
            equal=int(np.isclose(a[:, 1], a[:, 2]).sum()),
            mae=abs(a[:, 1] - a[:, 2]).mean(),
        )
    print(verified)
    put(
        "freeport-feed.json",
        dict(url=URL, sha256=hashlib.sha256(body).hexdigest(), comparisons=verified),
    )
    (HERE / "cdec-fpt.json").write_bytes(body)


if __name__ == "__main__":
    run()
