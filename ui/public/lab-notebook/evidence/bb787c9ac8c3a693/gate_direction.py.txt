"""Verify the axial sign against a published diversion without model output."""
import csv
from datetime import datetime
from collections import Counter
import openpyxl
import numpy as np
from marsh import DIGEST, MC, PST, PACIFIC, sha, save, utc

SOURCE = "https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=NSL&SensorNums=20&dur_code=E&Start=2018-08-02T00%3A00&End=2018-09-08T00%3A00"
CFS = 0.3048**3

def summer():
    assert sha(MC / "smscg-log.xlsx") == DIGEST
    wb = openpyxl.load_workbook(MC / "smscg-log.xlsx", read_only=True, data_only=True)
    steps = [v[0] for v in wb["Sheet1"].values if isinstance(v[0], datetime)
             and v[0].strftime("%Y%m%d") in ("20180802","20180907")]
    assert len(steps) == 2
    wb.close()
    p = MC / "2018.csv"
    with p.open() as f:
        rows = list(csv.DictReader(f))
    freq = Counter(r["DATE TIME"] for r in rows)
    data = {}
    for r in rows:
        assert (r["STATION_ID"],r["SENSOR_NUMBER"],r["UNITS"]) == ("NSL","20","CFS")
        if r["DATA_FLAG"].strip() or freq[r["DATE TIME"]] > 1 or r["DATE TIME"] != r["OBS DATE"]:
            continue
        try:
            q = float(r["VALUE"])
        except ValueError:
            continue
        stamp = int(datetime.strptime(r["DATE TIME"], "%Y%m%d %H%M").replace(tzinfo=PST).timestamp())
        if stamp % 900 == 0 and abs(q) < 100000:
            data[stamp] = q * CFS
    checks = {}
    for zone, tz in (("PST",PST),("Pacific",PACIFIC)):
        i, j = (int(x.replace(tzinfo=tz).timestamp()) for x in steps)
        times = np.arange(i // 900 * 900 + 900, j + 1, 900)
        y = np.array([data.get(t, np.nan) for t in times])
        n = np.isfinite(y).sum()
        estimate = np.nansum(y) * 900
        err = np.nanmax(abs(y)) * 900 * (len(times)-n)
        enough = n >= .95 * len(times) and abs(estimate) > err and abs(abs(estimate)/196e6-1) <= .2
        checks[zone] = dict(start=utc(i), end=utc(j), support=n, possible=len(times),
                            net_m3=estimate, gap_bound_m3=err, sign=int(np.sign(estimate)) if enough else 0)
    return dict(url=SOURCE,sha256=sha(p), intervention=checks)


def contrasts():
    means, pairs = {}, {}
    for c in ("oct03", "aug19", "nov02"):
        with np.load(MC / (c + "-cdec.npz")) as x:
            q = x["NSL20"][1:] * CFS
        means[c] = dict(flow_m3s=np.nanmean(q), n=np.isfinite(q).sum(), possible=len(q))
        if c != "oct03":
            dq = means[c]["flow_m3s"] - means["oct03"]["flow_m3s"]
            enough = min(m["n"] / m["possible"] for m in means.values()) >= .95
            passed = enough and abs(dq) > 10 and dq * means[c]["flow_m3s"] > 0
            pairs[c] = dict(delta_m3s=dq, sign=int(np.sign(dq)) if passed else 0)
    return dict(averages=means, comparisons=pairs)


if __name__ == "__main__":
    result = dict(published_period=summer(), newer_periods=contrasts())
    print(result)
    save("orientation.json", result)
