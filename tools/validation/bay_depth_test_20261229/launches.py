"""Build immutable per-issue histories without loading future sensor arrays."""

import hashlib
import os
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from numpy.lib import format
from partition import read
from port import CORE, ROOT, ST, SUP, VAL, content, digest, save

C35 = Path(os.environ["C35"])
C36 = Path(os.environ["C36"])
DEV = ("oct03", "oct18", "nov02")
TRANSFER = ("aug19", "sep03", "nov19")
DATES = DEV + TRANSFER
FORM = ST / "form"
TRACE = ST / "trace"


def stamp(t):
    return str(np.datetime64(int(t), "s")) + "Z"


def source(c):
    assert c in DATES
    paths = []
    for label in (c + "-warm.json", c + "-truth.npz"):
        rel = "hypothesis/" + c + "/" + label
        f = ROOT / rel
        assert digest(f) == CORE[rel]["sha256"]
        paths.append(f)
    for rel in (
        "bay_franks_20261228/" + c + "-observed.npz",
        "bay_tidal_reach_20261228/" + c + "-margin.npz",
    ):
        f = VAL / rel
        assert digest(f) == SUP[rel]
        paths.append(f)
    return paths


def earlier(filename, key, stop):
    with ZipFile(filename) as z, z.open(key + ".npy") as stream:
        v = format.read_magic(stream)
        assert v in ((1, 0), (2, 0))
        reader = (
            format.read_array_header_1_0
            if v == (1, 0)
            else format.read_array_header_2_0
        )
        shape, col_major, dtype = reader(stream)
        assert not col_major and dtype.kind in "iuf" and 2017 <= stop <= shape[0]
        width = dtype.itemsize * int(np.prod(shape[1:]))
        stream.read((stop - 2017) * width)
        data = stream.read(2017 * width)
        assert len(data) == 2017 * width
        return np.frombuffer(data, dtype=dtype).reshape((2017, *shape[1:])), int(
            shape[0] - stop
        )


def files():
    code = {}
    for folder, names in [
        (C36, "flushing propagation paths admittance memory partition resilience"),
        (C35, "port envelope"),
        (VAL / "bay_forecast_layers_20261229", "sky engine cutoff"),
    ]:
        for k in names.split():
            src = folder / (k + ".py")
            code[src.relative_to(VAL).as_posix()] = hashlib.sha256(
                src.read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest()
    checked = set()
    for group in (
        "flushing",
        "propagation",
        "paths",
        "admittance",
        "memory",
        "partition",
        "resilience",
    ):
        for line in (C36 / (group + ".sha256")).read_text().splitlines():
            expected, name = line.split("  ")
            key = C36.name + "/" + name
            if key in code:
                assert code[key] == expected
                checked.add(key)
    assert len(checked) == 7
    return code


def stage(c):
    m, truth, obs, field = source(c)
    meta = read(m)
    with np.load(obs) as z:
        names = z["names"].tolist()
    j = [
        meta["names"].index(
            {"VCU": "Victoria Canal near Byron", "OH4": "Old R at Highway 4"}.get(v, v)
        )
        for v in names
    ]
    assert sorted(j) == list(range(43)) and j[2:10] == list(range(35, 43))
    stop = int(meta["issue"]) + 1
    assert meta["truth"] == digest(truth)
    raw, remain = earlier(truth, "time", stop)
    values, extra = earlier(truth, "values", stop)
    assert remain == extra and np.all(np.diff(raw) == 300)
    t = raw[::3]
    y = values[::3][:, j]
    assert t[-1] == raw[-1] and len(t) == 673 and y.shape == (673, 43)
    n = 1328 if c == "nov19" else 1344
    targets = t[-1] + 900 * np.arange(1, n + 1)
    with np.load(field) as z:
        assert np.array_equal(z["t"], targets)
        base = z["y"]
    assert base.shape == (n, 43) and np.isfinite(base).all() and np.all(base >= 0.0)
    pre = content({"t": t, "y": y})
    if c in DEV:
        assert pre == read(C36 / "partition-predictions.json")[c]["train"]
    np.savez(FORM / (c + "-train.npz"), t=t, y=y)
    np.savez(FORM / (c + "-field.npz"), base=base)
    return {
        "names": names,
        "issue": int(t[-1]),
        "cutoff": stamp(t[-1]),
        "begin": stamp(t[0]),
        "first": stamp(targets[0]),
        "last": stamp(targets[-1]),
        "n": n,
        "period": "development" if c in DEV else "transfer",
        "hours": n / 4.0,
        "train": pre,
        "field": content({"base": base}),
        "omitted_five_minute_rows": remain,
        "signatures": {p.name: digest(p) for p in (m, truth, obs, field)},
    }


def main():
    receipts = {c: stage(c) for c in DATES}
    windows = {
        c: set(range(q["issue"] + 900, q["issue"] + 900 * q["n"] + 1, 900))
        for c, q in receipts.items()
    }
    overlaps = {}
    for c, q in receipts.items():
        train = set(range(q["issue"] - 604800, q["issue"] + 1, 900))
        common = {
            k: len(window & train) for k, window in windows.items() if window & train
        }
        assert all(k != c and max(windows[k]) < min(windows[c]) for k in common)
        assert all(not (windows[c] & w) for k, w in windows.items() if c != k)
        assert q["names"] == receipts["oct03"]["names"]
        overlaps[c] = common
    save(
        "launches",
        {
            "receipts": receipts,
            "code": files(),
            "earlier_target_rows_in_training": overlaps,
        },
    )


if __name__ == "__main__":
    main()
