"""Narrow DAP2 reader for only a single Deltares altitude time slice."""

import json
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from struct import unpack_from
from urllib.parse import quote

import numpy as np

from collect import read_one, save, sha
from metadata import BASE_DIR, DAP
from tiles import TARGET, catalog, get


def parse(ticket, ids=False):
    raw = (BASE_DIR / ticket["name"]).read_bytes()
    assert ticket["status"] == 200 and sha(raw) == ticket["sha256"]
    header, wire = raw.split(b"Data:\n", 1)
    dds = header.decode("ascii")
    kind = "Int16 isource" if ids else "Float64 z"
    assert kind + "[time = 1][y = 625][x = 500]" in dds
    assert (
        "Float64 time[time = 1]" in dds
        and "Int32 x[x = 500]" in dds
        and "Int32 y[y = 625]" in dds
    )

    def array(offset, count, dtype):
        assert unpack_from(">II", wire, offset) == (count, count)
        vals = np.frombuffer(wire, dtype=dtype, count=count, offset=offset + 8)
        return vals, offset + 8 + vals.nbytes

    z, j = array(0, 625 * 500, ">i4" if ids else ">f8")
    t, j = array(j, 1, ">f8")
    y, j = array(j, 625, ">i4")
    x, j = array(j, 500, ">i4")
    assert j == len(wire)
    assert datetime.fromtimestamp(t[0] * 86400, UTC).year == TARGET
    [code] = re.findall(r"vaklodingenKB(\d+_\d+)\.nc", dds)
    assert code in ticket["url"]
    assert (np.diff(x) == 20).all() and (np.abs(np.diff(y)) == 20).all()
    data = np.array(z, dtype=float).reshape(len(y), len(x))
    if ids:
        data[data == -32767] = np.nan
    else:
        data[data > 9.0e36] = np.nan
        assert np.nanmin(data) > -100 and np.nanmax(data) < 80
    if y[-1] < y[0]:
        y = y[::-1]
        data = data[::-1]
    return x, y, data


def info(ticket):
    x, y, z = parse(ticket)
    return {
        "shape": list(z.shape),
        "x_bounds": [int(x[0]), int(x[-1])],
        "y_bounds": [int(y[0]), int(y[-1])],
        "count": int(np.isfinite(z).sum()),
        "min": float(np.nanmin(z)),
        "max": float(np.nanmax(z)),
    }


def main():
    records = json.loads(Path("tile-times.json").read_bytes())
    output = {}
    for i, name, xy in catalog():
        row = records[str(i)]
        assert row["file"] == name
        if not row["indices"] or not any("osch19biTT20" in s for s in row["labels"]):
            continue
        [j] = row["indices"]
        assert str(TARGET) in str(row["labels"])
        if i == 46:
            assert j == 5
            receipt = json.loads(Path("sample.json").read_bytes())
        else:
            receipt = get(i, name, j)
            time.sleep(3.0)
        output[i] = receipt
        save(output, "elevations")
        if receipt.get("failure"):
            return
        stat = info(receipt)
        assert np.allclose([stat["x_bounds"], stat["y_bounds"]], xy)
        receipt.update(stat)
        if len(row["labels"]) > 1:
            query = quote(f"isource[{j}:1:{j}][0:1:624][0:1:499]", safe=":")
            receipt["ids"] = read_one(
                DAP + name + ".dods?" + query,
                BASE_DIR / f"source-{i}.dods",
                limit=1_300_000,
            )
            save(output, "elevations")
            time.sleep(3.0)
            if receipt["ids"].get("failure"):
                return
            _x, _y, labels = parse(receipt["ids"], True)
            _, _, z = parse(receipt)
            print(i, np.unique(labels[np.isfinite(z)]), flush=True)
        save(output, "elevations")
        print(i, stat["count"], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "data":
        main()
    else:
        print(info(json.loads(Path("sample.json").read_bytes())))
