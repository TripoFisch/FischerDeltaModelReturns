"""NOAA archived CNRFC products. Do not infer a release from local inflow."""

import csv
import io
import sys
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from zipfile import ZipFile

import numpy as np
import route_inputs as earlier

from orders_source import CACHE, CFS, CNRFC, PRIOR, H, digest, get, read, save

LINK = {"early": "check", "nov": "dev", "wet": "test"}
OPEN = tuple(LINK)
GROUP = {
    **{k: earlier.DATES[v] for k, v in LINK.items()},
    "new": ["2026" + k for k in ("0117", "0124", "0131", "0207", "0214", "0221")],
}
IDS = (
    "SHDC1",
    "KWKC1L",
    "RDGC1",
    "CWCC1",
    "CWAC1",
    "COTC1",
    "BDBC1L",
    "BDBC1",
    "CLUC1",
    "WLKC1",
)
ERR = ("", "NA", "N/A", "M")


def issue(day):
    t = datetime.strptime(day, "%Y%m%d").replace(tzinfo=UTC, hour=12)
    assert any(day in group for group in GROUP.values())
    return t


def retrieve():
    from seal_orders import check

    check()
    output = {}
    for d in GROUP["new"]:
        for k, label in (("det", "csv_export"), ("hefs", "hefs_csv_hourly")):
            url = CNRFC + "csv/" + d + "12_UpperSacramento_" + label + ".zip"
            key = d + "-" + k
            path, q = get(key, url)
            output[key] = {**q, "file": path.name}
            print(key, q["status"], q["bytes"], flush=True)
    save("issued-new", output)


def resolve(group, day, k):
    key = day + "-" + k
    if group == "new":
        q = read("issued-new")[key]
        p = CACHE / q["file"]
        epoch = q["modified"]
    else:
        # Only the local index lookup is redirected. Its source files remain read-only.
        earlier.CACHE = PRIOR
        q = earlier.read("cnrfc-" + LINK[group])[key]
        p = earlier.loc(q)
        epoch = int(parsedate_to_datetime(q["source_modified"]).timestamp())
    assert digest(p) == q["sha256"]
    info = {
        "key": key,
        "url": q["url"],
        "sha256": q["sha256"],
        "modified": epoch,
        "status": q["status"],
    }
    if q["status"] != 200 or not epoch:
        return None, info
    origin = issue(day)
    delta = epoch - int(origin.timestamp())
    if not 0 < delta < 20 * H:
        return None, info
    with ZipFile(p) as pack:
        [name] = pack.namelist()
        assert day + "12" in name and "UpperSacramento" in name
        assert pack.getinfo(name).file_size < 35000000
        with io.TextIOWrapper(pack.open(name), encoding="utf-8-sig") as stream:
            rows = csv.reader(stream)
            keys, types = next(rows), next(rows)
            assert len(keys) == len(types) and keys[0] == "GMT"
            idx = [
                [
                    i
                    for i, s in enumerate(keys)
                    if s == site and types[i] == ("SQIN" if s == "BDBC1L" else "QINE")
                ]
                for site in IDS
            ]
            info["columns"] = {s: len(z) for s, z in zip(IDS, idx, strict=True)}
            m = len(idx[0])
            if not m or any(len(j) != m for j in idx):
                return None, info
            assert (k == "det" and m == 1) or (k == "hefs" and m > 1)
            ix = np.array(idx).ravel()
            v = np.full((356, len(IDS), m), np.nan)
            stamps = set()
            for row in rows:
                t = datetime.fromisoformat(row[0]).replace(tzinfo=UTC)
                h = (t - origin).total_seconds() / H
                assert h == int(h) and t not in stamps and len(row) == len(keys)
                stamps.add(t)
                if 20 <= h < 356:
                    values = [
                        np.nan if row[j].strip() in ERR else float(row[j]) * 1000 * CFS
                        for j in ix
                    ]
                    v[int(h)] = np.array(values).reshape(len(IDS), m)
    future = v[20:]
    assert not np.any(future < 0)
    full = future.reshape(14, 24, len(IDS), m).mean(1)
    info["days"] = np.isfinite(full).all(-1).sum(0).tolist()
    info["issued"] = int(origin.timestamp())
    info["launch"] = int((origin + timedelta(hours=20)).timestamp())
    info["last"] = int(max(stamps).timestamp())
    info["n"] = m
    return future, info


def build(groups):
    for group in groups:
        archive = {}
        info = {}
        for d in GROUP[group]:
            for k in ("det", "hefs"):
                data, record = resolve(group, d, k)
                info[d + "-" + k] = record
                if data is not None:
                    archive[d + k] = data
        save("clock-" + group, info)
        # Truncate nothing when counting support, including incomplete provider days.
        np.savez_compressed(CACHE / ("prediction-" + group + ".npz"), **archive)
        print(
            group,
            len(info),
            len(archive),
            {tuple(v.get("days", ())) for v in info.values()},
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        build(OPEN)
    elif sys.argv[1:] == ["retrieve"]:
        retrieve()
    elif sys.argv[1:] == ["challenge"]:
        from seal_orders import check

        check()
        build(["new"])
    else:
        raise ValueError("Specify development, retrieve or challenge.")
