"""Fixed UTC clocks, DWR gate schedules and isolated experiment paths."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import os

import numpy as np

HERE = Path(__file__).resolve().parent
MC = Path(os.environ["MC"])
TR = Path(os.environ["TR"])
HIST = Path(os.environ["RESEARCH"]) / "hypothesis"
LOG = "https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx"
DIGEST = "ccbffbba803095a83475628e8641c83787e7e0ad0eb320e192f0276c15ae1d98"
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
PST = timezone(timedelta(hours=-8))
PACIFIC = ZoneInfo("America/Los_Angeles")
GATE = "montezuma_salinity_control"
RADIAL = ("mscs_op", "mscs_fract_tonode", "mscs_fract_fromnode")


def package(c):
    return Path(os.environ["POOL"]) / ("nov19-frozen" if c == "nov19" else "frozen-20261204")


def clock(c):
    record = json.loads((HIST / c / (c + "-warm.json")).read_bytes())
    start, end = record["origin"], record["end"]
    dt = datetime.fromtimestamp(start, timezone.utc)
    assert dt.year == 2026 and dt.strftime("%b%d").lower() == c
    assert end - start == (332 if c == "nov19" else 336) * 3600
    return start, end


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(p, d):
    (HERE / p).write_text(json.dumps(d, indent=1, allow_nan=False, default=lambda v: v.item()) + "\n")


def records():
    """Keep state, suppress extraneous workbook text and record exact Excel row."""
    import openpyxl
    book = MC / "smscg-log.xlsx"
    assert sha(book) == DIGEST
    x = openpyxl.load_workbook(book, read_only=True, data_only=True)
    result = []
    for i, r in enumerate(x["Sheet1"].values, 1):
        if not isinstance(r[0], datetime) or r[0] < datetime(2026, 7, 1):
            continue
        assert r[0].tzinfo is None and r[1] == "IN"
        assert set(r[2:5]) <= {"Closed", "Tidal", "Open"}
        assert ("Open" not in r[2:5]) or r[2:5].count("Open") == 3
        result.append({"row": i, "recorded": r[0].isoformat(), "flashboards": r[1],
                       "gates": list(r[2:5]), "PST": int(r[0].replace(tzinfo=PST).timestamp()),
                       "Pacific": int(r[0].replace(tzinfo=PACIFIC).timestamp())})
    x.close()
    assert len(result) == 10
    return result


def log_states(ts, clock_name):
    rows = json.loads((HERE / "dwr.json").read_bytes())["rows"]
    t = np.array([r[clock_name] for r in rows])
    assert np.all(np.diff(t) > 0) and ts.min() >= t[0]
    idx = np.searchsorted(t, ts, side="right") - 1
    n = np.array([3 - r["gates"].count("Closed") for r in rows])[idx]
    mode = np.array([1.0 if "Open" in r["gates"] else -10.0 for r in rows])[idx]
    return mode, n


def schedule(c, arm, ts, ts_in):
    """Edit only the three radial series after issue. No change to lock or flashboards."""
    start, end = clock(c)
    ix = (ts > start) & (ts <= end)
    t = ts[ix]
    assert len(t) == (end - start) // 300
    key = "Pacific" if arm.endswith("pac") else "PST"
    method = arm.removesuffix("pac")
    mode, n = log_states(t if method not in ("hold", "planned") else np.full_like(t, start), key)
    x = np.column_stack([ts_in[k][ix] for k in RADIAL])
    if method == "count":
        x[:, 1:] *= n[:, None] / 3.0
    elif method != "base":
        if method == "planned":
            assert c == "aug19"
            when = datetime(2026, 8, 30, tzinfo=PST if key == "PST" else PACIFIC)
            mode[t >= int(when.timestamp())] = 1
        assert method in ("physical", "hold", "planned", "mode")
        x[:, 0] = mode
        x[:, 1] = 0.667 if method == "mode" else n / 3
        x[:, 2] = np.where(mode == 1.0, x[:, 1], 0.0)
    return ix, x
