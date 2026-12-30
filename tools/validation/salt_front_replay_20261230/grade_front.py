"""Score delayed hydraulic corrections on the previously opened dense matches."""

import csv
import json
from pathlib import Path
import sys

import numpy as np

from freeze_shape import OLD, controls, read
from front import CASES, NAMES
from verify_delivery import grade, overview, write_rows

HERE = Path(__file__).resolve().parent
METHODS = ("hold", "station", *NAMES, *("pair_" + k for k in NAMES))


def score(dest):
    log = json.loads((HERE / "receipts.json").read_bytes())
    locked = {c: read(dest / (c + ".npz"), log[c]["lock"]) for c in CASES}
    index = controls()[0]
    with (HERE.parent / "salt_delivery_20261230/qual.csv").open() as stream:
        matches = {
            (r["case"], r["station"], r["band"]): r for r in csv.DictReader(stream)
        }
    rows, comparisons = [], []
    for case in CASES:
        y = read(OLD / "proof" / (case + "-match.npz"), index["cases"][case]["target"])
        f = locked[case]
        np.testing.assert_array_equal(f["t"], y["t"])
        np.testing.assert_array_equal(f["raw"], y["base"])
        for band, sel in [
            ("five", slice(0, 480)),
            ("d14", slice(1248, None)),
            ("whole", slice(None)),
        ]:
            for j, station in enumerate(index["stations"]):
                ot = y["y"][sel, j]
                ok = np.isfinite(ot)
                if ok.sum() < 24 or not np.isfinite(f["station"][0, j]):
                    continue
                item = dict(
                    case=case,
                    site=station,
                    band=band,
                    n=int(ok.sum()),
                    slots=len(ok),
                )
                for name in METHODS:
                    p = f[name.removeprefix("pair_")][sel, j][ok]
                    if name.startswith("pair_"):
                        p = 0.5 * (p + f["station"][sel, j][ok])
                    item[name], item[name + "_mae"] = grade(ot[ok], p)
                q = matches.get((case, station, band))
                if q:
                    assert item["n"] == int(q["n"])
                    for method, field in [
                        ("station", "mean"),
                        ("uniform", "hydraulic"),
                        ("raw", "raw"),
                        ("pair_uniform", "pair_mean"),
                    ]:
                        assert abs(item[method] - float(q[field])) < 1.0e-5
                    comparisons.append(
                        dict(**item, qual=float(q["qual"]), core=int(q["core"]))
                    )
                if ok.sum() >= 0.8 * len(ok):
                    rows.append(item)
    assert len({(r["case"], r["site"], r["band"]) for r in rows}) == len(rows)
    assert {"CSE", "PCT", "JER"} <= {r["site"] for r in rows}
    result = {}
    for band in ("five", "whole", "d14"):
        part = [r for r in rows if r["band"] == band]
        for group in ("all", *CASES, "CSE", "JER", "PCT"):
            group_rows = [r for r in part if group in ("all", r["case"], r["site"])]
            for prefix in ("", "pair_"):
                keys = [prefix + k for k in NAMES]
                tag = band + "_" + group + "_" + (prefix or "hydro")
                o = overview(group_rows, ["hold", "station", *keys], prefix + "uniform")
                result[tag] = o
                if group in ("all", "CSE", "JER", "PCT") and group_rows:
                    print(
                        tag,
                        o["n"],
                        *[
                            "%.3f/%.3f(%d)" % (o[k]["rmse"], o[k]["mae"], o[k]["large"])
                            for k in keys
                        ],
                    )
        if band != "d14":
            for group in ("all", "core"):
                shared = [
                    r
                    for r in comparisons
                    if r["band"] == band and (group == "all" or r["core"])
                ]
                assert len(shared) == (21 if group == "all" else 15)
                o = overview(shared, ["qual", *METHODS], "qual")
                result[band + "_qual_" + group] = o
                print(
                    band,
                    group,
                    "QUAL",
                    *[
                        "%.3f/%d" % (o[k]["rmse"], o[k]["wins"])
                        for k in ("qual", *METHODS)
                    ],
                )
    write_rows(dest / "dense.csv", rows)
    write_rows(dest / "qual.csv", comparisons)
    (dest / "groups.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    score(Path(sys.argv[1]))
