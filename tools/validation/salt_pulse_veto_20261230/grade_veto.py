"""Grade on immutable delivery masks with two control forecasts."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pulse_veto
from assess_memory import measure
from freeze_shape import OLD, controls, read
from front import CASES
from grade_transfer import summary
from latency_clock import MODES
from latency_score import BANDS, BASE
from verify_delivery import overview, write_rows

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "salt_pulse_latency_20261230"
MID = "pair_midpoint"


def rows(folder, directory, methods):
    index = controls()[0]
    receipt = json.loads((directory / "receipts.json").read_bytes())
    earlier = json.loads((PREVIOUS / "receipts.json").read_bytes())
    assert set(receipt) == set(earlier) == {m + "-" + c for c in CASES for m in MODES}
    data = {}
    for key, r in receipt.items():
        assert r["prior"] == earlier[key]["lock"]
        data[key] = read(folder / (key + ".npz"), r["lock"])
    truth = {
        c: read(OLD / "proof" / (c + "-match.npz"), index["cases"][c]["target"])
        for c in CASES
    }
    outputs = []
    for name in ("dense", "qual"):
        batch = []
        with (PREVIOUS / (name + ".csv")).open() as f:
            for r in csv.DictReader(f):
                c = r["case"]
                model = data[r["mode"] + "-" + c]
                obs = truth[c]
                np.testing.assert_array_equal(model["t"], obs["t"])
                j = index["stations"].index(r["site"])
                sl = BANDS[r["band"]]
                y = obs["y"][sl, j]
                ok = np.isfinite(y)
                assert ok.sum() >= 24 and (name == "qual" or ok.mean() >= 0.8)
                scores = measure(model, y[ok], ok, sl, j, ["hold", *methods])
                assert scores["n"] == int(r["n"])
                for k in ("hold", BASE, MID):
                    for label in (k, k + "_mae"):
                        assert abs(float(r[label]) - scores[label]) < 1.0e-6
                row = {k: r[k] for k in ("mode", "case", "band", "site")}
                row["shared"] = int(r["shared"])
                if name == "qual":
                    row.update(qual=float(r["qual"]), core=int(r["core"]))
                batch.append({**row, **scores})
        outputs.append(batch)
    return outputs


def compare(batch, methods, ref):
    if ref == "qual":
        result = overview(batch, ["qual", *methods], ref)
    else:
        result = summary(batch, methods, BASE)
    for k in methods:
        z = result[k]
        z["lost"] = sum(
            int(r[BASE] + 1.0e-5 < r[ref] and r[k] + 1.0e-5 >= r[ref]) for r in batch
        )
        z["margin"] = float(np.mean([r[k] - r[ref] for r in batch]))
        z["mid_losses"] = sum(int(r[k] > r[MID] + 1.0e-5) for r in batch)
        z["mid_large"] = sum(int(r[k] > 1.05 * r[MID] + 1.0e-5) for r in batch)
        z["joint"] = 0
        for c in {r["case"] for r in batch}:
            part = [r for r in batch if r["case"] == c]
            z["joint"] += int(
                all(
                    sum(r[k + s] - r[BASE + s] for r in part) < -1.0e-5 * len(part)
                    for s in ("", "_mae")
                )
            )
    return result


def score(folder, directory=HERE, study=pulse_veto):
    methods = [BASE, MID, *["pair_" + k for k in study.NAMES]]
    dense, qual = rows(folder, directory, methods)
    groups = {}
    for m in MODES:
        for band in BANDS:
            subset = [r for r in dense if r["mode"] == m and r["band"] == band]
            for group in (
                "all",
                "shared",
                "MAL",
                "EMM",
                "CSE",
                "RVB",
                "JER",
                "ANH",
                "PCT",
            ):
                batch = [
                    r
                    for r in subset
                    if group in ("all", r["site"])
                    or (group == "shared" and r["shared"])
                ]
                if not batch:
                    continue
                z = compare(batch, methods, "hold")
                groups[f"{m}_{band}_{group}"] = z
                if group == "all":
                    print(
                        m,
                        band,
                        len(batch),
                        *[
                            f"{z[k]['rmse']:.3f}/{z[k]['mae']:.3f}({z[k]['large']},{z[k]['joint']},{z[k]['lost']})"
                            for k in methods
                        ],
                    )
            if band in ("five", "whole"):
                for core in (0, 1):
                    batch = [
                        r
                        for r in qual
                        if r["mode"] == m and r["band"] == band and r["core"] >= core
                    ]
                    assert len(batch) == (15 if core else 21)
                    groups[f"{m}_{band}_qual{core}"] = compare(batch, methods, "qual")
    write_rows(folder / "qual.csv", qual)
    write_rows(folder / "dense.csv", dense)
    (folder / "groups.json").write_text(
        json.dumps(groups, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    score(Path(sys.argv[1]))
