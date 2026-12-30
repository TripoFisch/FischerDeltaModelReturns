"""Verify delayed predictions, support and nominal scores before comparing treatments."""

from pathlib import Path
import csv
import json
import sys
import numpy as np
from freeze_delivery import KEYS, MODES, CASES, ROOT
from freeze_shape import controls, read, OLD
from grade_transfer import summary, FIRST
from verify_delivery import grade, write_rows, overview

HERE = Path(__file__).resolve().parent
METHODS = ("hold", "station", *KEYS, *["pair_" + k for k in KEYS])
BANDS = {
    "one": slice(0, 96),
    "five": slice(0, 480),
    "whole": slice(None),
    "d14": slice(1248, None),
}


def previous(name):
    with (ROOT / "salt_phase_trust_20261230" / (name + ".csv")).open() as f:
        return {(r["case"], r["site"], r["band"]): r for r in csv.DictReader(f)}


def agree(r, reference):
    assert int(reference["n"]) == r["n"]
    for k in (
        "hold",
        "station",
        "uniform",
        "continuous",
        "coherent",
        "pair_uniform",
        "pair_continuous",
        "pair_coherent",
    ):
        assert abs(float(reference[k]) - r[k]) < 1.0e-6


def evaluate(folder):
    receipts = json.loads((HERE / "receipts.json").read_bytes())
    assert len(receipts) == len(CASES) * len(MODES)
    locked = {k: read(folder / (k + ".npz"), v["lock"]) for k, v in receipts.items()}
    index = controls()[0]
    dense = previous("dense")
    among = previous("qual")
    rows, paired = [], []
    for case in CASES:
        obs = read(
            OLD / "proof" / (case + "-match.npz"), index["cases"][case]["target"]
        )
        eligible = np.logical_and.reduce(
            [np.isfinite(locked[mode + "-" + case]["station"][0]) for mode in MODES]
        )
        for mode in MODES:
            forecasts = locked[mode + "-" + case]
            np.testing.assert_array_equal(obs["t"], forecasts["t"])
            for j, site in enumerate(index["stations"]):
                if not np.isfinite(forecasts["station"][0, j]):
                    continue
                for band, s in BANDS.items():
                    y = obs["y"][s, j]
                    ok = np.isfinite(y)
                    if ok.sum() < 24:
                        continue
                    r = dict(
                        case=case,
                        site=site,
                        band=band,
                        mode=mode,
                        n=int(ok.sum()),
                        shared=int(eligible[j]),
                    )
                    station = forecasts["station"][s, j][ok]
                    for key in METHODS:
                        model = forecasts[key.removeprefix("pair_")][s, j][ok]
                        if key.startswith("pair_"):
                            model = 0.5 * (model + station)
                        r[key], r[key + "_mae"] = grade(y[ok], model)
                    old = among.get((case, site, band))
                    if old is not None:
                        assert r["n"] == int(old["n"])
                        if mode == "now":
                            agree(r, old)
                        paired.append(
                            dict(**r, qual=float(old["qual"]), core=int(old["core"]))
                        )
                    if ok.sum() >= 0.8 * len(ok):
                        if mode == "now":
                            agree(r, dense.pop((case, site, band)))
                        rows.append(r)
    assert not dense
    result = {}
    for mode in MODES:
        print(mode)
        for band in BANDS:
            data = [r for r in rows if r["band"] == band and r["mode"] == mode]
            for group in ("all", "shared", "earlier", "transfer"):
                batch = [
                    r
                    for r in data
                    if group == "all"
                    or (group == "shared" and r["shared"])
                    or group == ("earlier" if r["case"] in FIRST else "transfer")
                ]
                for prefix in ("", "pair_"):
                    methods = [prefix + k for k in KEYS]
                    score = summary(
                        batch, ["hold", "station", *methods], prefix + "uniform"
                    )
                    for m in methods:
                        score[m]["joint_dates"] = 0
                        for case in CASES:
                            x = [r for r in batch if r["case"] == case]
                            if x and all(
                                sum(r[m + s] - r[prefix + "uniform" + s] for r in x)
                                < -1.0e-5
                                for s in ("", "_mae")
                            ):
                                score[m]["joint_dates"] += 1
                    result[
                        "_".join(
                            [mode, band, group, "paired" if prefix else "hydraulic"]
                        )
                    ] = score
                    if prefix and group in ("all", "shared"):
                        print(
                            band,
                            group,
                            len(batch),
                            *[
                                "%.3f/%.3f(%d,%d)"
                                % (
                                    score[k]["rmse"],
                                    score[k]["mae"],
                                    score[k]["large"],
                                    score[k]["joint_dates"],
                                )
                                for k in methods
                            ],
                        )
            if band in ("five", "whole"):
                for core in (False, True):
                    sub = [
                        r
                        for r in paired
                        if r["band"] == band
                        and r["mode"] == mode
                        and (r["core"] or not core)
                    ]
                    z = overview(sub, ["qual", *METHODS], "qual")
                    result[
                        mode + "_" + band + "_qual_" + ("core" if core else "all")
                    ] = z
                    print(
                        band,
                        "core" if core else "QUAL",
                        len(sub),
                        *[
                            "%.3f/%d" % (z[k]["rmse"], z[k]["wins"])
                            for k in ["qual", *["pair_" + m for m in KEYS]]
                        ],
                    )
    write_rows(folder / "dense.csv", rows)
    write_rows(folder / "qual.csv", paired)
    (folder / "groups.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
