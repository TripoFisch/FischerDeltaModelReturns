"""Verify forecast receipts first. Report identical observations, previous scores and exclusions."""

import csv
import json
from pathlib import Path
import sys
import numpy as np

from prepare_transfer import model
from front import CASES
from freeze_shape import OLD, read, controls
from verify_delivery import grade, overview, write_rows

HERE = Path(__file__).resolve().parent.parent
FIRST = {"oct03", "oct18", "nov02"}
HOT = ("CSE", "PCT", "JER", "SSI", "ANH", "HUN", "SRH", "SJG")


def archived(name):
    with (HERE / "salt_front_replay_20261230" / name).open() as stream:
        return {(r["case"], r["site"], r["band"]): r for r in csv.DictReader(stream)}


def summary(rows, keys, reference):
    result = overview(rows, keys, reference)
    if not rows:
        return result
    for key in keys:
        delta = np.array([r[key] - r[reference] for r in rows])
        for dimension in ("case", "site"):
            ids = np.array([r[dimension] for r in rows])
            values = np.unique(ids)
            result[key][dimension + "_wins"] = int(
                sum(delta[ids == v].mean() < -1.0e-5 for v in values)
            )
            left = (
                [float(delta[ids != v].mean()) for v in values]
                if len(values) > 1
                else []
            )
            result[key]["omit_" + dimension] = [min(left), max(left)] if left else None
    return result


def grade_runs(kind, folder):
    names = ("uniform", "rank", *model(kind).NAMES)
    methods = ("hold", "station", *names, *["pair_" + n for n in names])
    receipts = json.loads(
        (
            HERE
            / (
                "salt_phase_trust_20261230"
                if kind == "phase"
                else "salt_" + kind + "_transfer_20261230"
            )
            / "receipts.json"
        ).read_bytes()
    )
    forecasts = {
        case: read(folder / (case + ".npz"), receipts[case]["lock"]) for case in CASES
    }
    index = controls()[0]
    check = archived("dense.csv")
    rivals = archived("qual.csv")
    rows = []
    pairs = []
    for case, f in forecasts.items():
        y = read(OLD / "proof" / (case + "-match.npz"), index["cases"][case]["target"])
        np.testing.assert_array_equal(f["t"], y["t"])
        np.testing.assert_array_equal(f["raw"], y["base"])
        for band, sl in [
            ("one", slice(0, 96)),
            ("five", slice(0, 480)),
            ("whole", slice(None)),
            ("d14", slice(1248, None)),
        ]:
            for j, site in enumerate(index["stations"]):
                target = y["y"][sl, j]
                ok = np.isfinite(target)
                if ok.sum() < 24 or not np.isfinite(f["station"][0, j]):
                    continue
                r = dict(
                    case=case, site=site, band=band, n=int(ok.sum()), slots=len(ok)
                )
                for name in methods:
                    x = f[name.removeprefix("pair_")][sl, j][ok]
                    if name.startswith("pair_"):
                        x = 0.5 * (x + f["station"][sl, j][ok])
                    r[name], r[name + "_mae"] = grade(target[ok], x)
                key = (case, site, band)
                if key in rivals:
                    previous = rivals[key]
                    assert int(previous["n"]) == r["n"]
                    for name in (
                        "uniform",
                        "rank",
                        "pair_uniform",
                        "pair_rank",
                        "hold",
                        "station",
                    ):
                        assert abs(float(previous[name]) - r[name]) < 1.0e-6
                    pairs.append(
                        dict(
                            **r,
                            qual=float(previous["qual"]),
                            core=int(previous["core"]),
                        )
                    )
                if ok.sum() < len(ok) * 0.8:
                    continue
                if band != "one":
                    previous = check.pop(key)
                    assert int(previous["n"]) == r["n"]
                    for name in (
                        "uniform",
                        "rank",
                        "pair_uniform",
                        "pair_rank",
                        "hold",
                        "station",
                    ):
                        assert abs(float(previous[name]) - r[name]) < 1.0e-6
                rows.append(r)
    assert not check and len(pairs) == len(rivals) == 42
    results = {}
    for band in ("one", "five", "whole", "d14"):
        part = [r for r in rows if r["band"] == band]
        for group in ("all", "earlier", "transfer", *CASES, *HOT):
            batch = [
                r
                for r in part
                if group
                in (
                    "all",
                    r["site"],
                    r["case"],
                    "earlier" if r["case"] in FIRST else "transfer",
                )
            ]
            for prefix in ("", "pair_"):
                keys = [prefix + k for k in names]
                tag = band + "_" + group + "_" + ("paired" if prefix else "hydraulic")
                z = summary(batch, ["hold", "station", *keys], prefix + "uniform")
                results[tag] = z
                if batch and (
                    group == "all"
                    or (
                        prefix and group in ("CSE", "PCT", "JER", "earlier", "transfer")
                    )
                ):
                    print(
                        tag,
                        len(batch),
                        *[
                            "%.3f/%.3f(%d,%d)"
                            % (
                                z[k]["rmse"],
                                z[k]["mae"],
                                z[k]["large"],
                                z[k]["case_wins"],
                            )
                            for k in keys
                        ],
                    )
        if band in ("five", "whole"):
            for group in ("all", "core"):
                batch = [
                    r
                    for r in pairs
                    if r["band"] == band and (group == "all" or r["core"])
                ]
                assert len(batch) == (21 if group == "all" else 15)
                z = overview(batch, ["qual", *methods], "qual")
                results[band + "_qual_" + group] = z
                print(
                    band,
                    "QUAL",
                    group,
                    *[
                        "%.3f/%d" % (z[k]["rmse"], z[k]["wins"])
                        for k in ["qual", *["pair_" + k for k in names]]
                    ],
                )
    for name, batch in [("dense", rows), ("qual", pairs)]:
        write_rows(folder / (name + ".csv"), batch)
    (folder / "groups.json").write_text(
        json.dumps(results, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    grade_runs(sys.argv[1], Path(sys.argv[2]))
