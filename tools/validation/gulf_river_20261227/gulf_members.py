"""Validate reach IDs and unit conversions against each public NWM ensemble member."""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import isclose
from pathlib import Path
from statistics import fmean
import sys

from gulf_products import FT3, H, HERE, REACHES, checked, instant, read, save

CURRENT = instant("2026-12-27T06:00Z")
OLD = instant("2026-12-10T00:00Z")
TEST = (6, 12, 336, 720)


def source(issue, member, lead):
    assert member in range(1, 5) and 6 <= lead <= 720 and not lead % 6
    start = datetime.fromtimestamp(issue, timezone.utc)
    day = start.strftime("%Y%m%d")
    filename = f"nwm.t{start:%H}z.long_range.channel_rt_{member}.f{lead:03d}.conus.nc"
    return day+"-"+filename, f"https://noaa-nwm-pds.s3.amazonaws.com/nwm.{day}/long_range_mem{member}/{filename}"


def extract(stream, issue, member, lead, reaches):
    import h5py
    import numpy as np

    with h5py.File(stream, "r") as ds:
        def stamp(key):
            return instant(ds.attrs[key].decode().replace("_", "T") + "Z")

        assert stamp("model_initialization_time") == issue
        assert stamp("model_output_valid_time") == issue + H*lead
        assert int(ds.attrs["ensemble_member_number"]) == member
        ids = ds["feature_id"][:]
        q = ds["streamflow"]
        assert ds["feature_id"].attrs["long_name"] == b"Reach ID"
        assert q.shape == ids.shape and q.attrs["units"] == b"m3 s-1"
        assert q.attrs["long_name"] == b"River Flow"
        scale, offset = float(q.attrs["scale_factor"].item()), float(q.attrs["add_offset"].item())
        assert isclose(scale, .01, rel_tol=1e-6) and offset == 0
        values = {}
        for reach in reaches:
            index, = np.flatnonzero(ids == int(reach))
            v = int(q[index])
            assert v != q.attrs["_FillValue"].item() and v >= 0
            values[reach] = dict(index=int(index), cms=v/100.)
        return values


def capture(folder):
    receipts = checked(folder, "fetch.jsonl")
    samples = {}
    for start, m, h in [(OLD, 1, 6)] + [(CURRENT, m, h) for m in range(1, 5) for h in TEST]:
        name, url = source(start, m, h)
        ref = receipts[name]
        assert ref["url"] == url
        changed = int(parsedate_to_datetime(ref["modified"][0]).timestamp())
        assert start <= changed <= ref["retrieved"]
        samples[name] = dict(available=changed, values=extract(folder/name, start, m, h, REACHES),
                             future_at_source=changed < start+h*H, future_at_receipt=ref["retrieved"] < start+h*H)
    return dict(samples=samples, receipts=receipts)


def compare(data, reach_records):
    rows = []
    for rid in REACHES:
        products = reach_records["reaches"][rid]["products"]["long_range"]
        for lead in TEST:
            values = {}
            for m in range(1, 5):
                name, _ = source(CURRENT, m, lead)
                values[f"member{m}"] = data["samples"][name]["values"][rid]["cms"] / FT3
            values["mean"] = fmean(values.values())
            for key, v in values.items():
                record = products[key]
                assert record["reference"] == CURRENT
                j = record["times"].index(CURRENT+lead*H)
                target = record["values"][j]
                rows.append(dict(reach=rid, member=key, hours=lead, archive_cfs=v, public_cfs=target,
                                 absolute=abs(v-target), passed=isclose(v, target, abs_tol=1., rel_tol=1e-4)))
    return dict(rows=rows, passed=all(r["passed"] for r in rows))


if __name__ == "__main__":
    target = HERE / "archive.json"
    products = read(HERE / "nwm.json")
    if len(sys.argv) == 2:
        result = capture(Path(sys.argv[1]))
        result["comparison"] = compare(result, products)
        save(target, result)
    report = read(target)
    assert report["comparison"] == compare(report, products)
    rows = report["comparison"]["rows"]
    print(len(rows), report["comparison"]["passed"], max(x["absolute"] for x in rows))
    print(sum(r["future_at_source"] for r in report["samples"].values()), "future")
    print(next((r for r in rows if not r["passed"]), None))
