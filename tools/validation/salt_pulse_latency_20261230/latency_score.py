"""Independent scoring using every pair admitted in the earlier as-of replay."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from assess_memory import measure
from freeze_shape import OLD, controls, read
from front import CASES
from grade_transfer import summary
from latency_clock import MODES, NAMES
from verify_delivery import overview, write_rows

HERE = Path(__file__).resolve().parent
OLDSTUDY = HERE.parent / "salt_phase_delivery_20261230"
BANDS = {
    "one": slice(0, 96),
    "five": slice(0, 480),
    "whole": slice(None),
    "d14": slice(1248, None),
}
BASE = "pair_continuous"
METHODS = [BASE, *["pair_" + n for n in NAMES]]


def paired(folder):
    idx = controls()[0]
    saved = json.loads((HERE / "receipts.json").read_bytes())
    prev = json.loads((OLDSTUDY / "receipts.json").read_bytes())
    assert set(saved) == set(prev) == {m + "-" + c for c in CASES for m in MODES}
    f = {}
    for key, d in saved.items():
        assert prev[key]["lock"] == d["prior"]
        f[key] = read(folder / (key + ".npz"), d["lock"])
    targets = {
        c: read(OLD / "proof" / (c + "-match.npz"), idx["cases"][c]["target"])
        for c in CASES
    }
    batches = []
    for file in ("dense", "qual"):
        rows = []
        with (OLDSTUDY / (file + ".csv")).open() as stream:
            for r in csv.DictReader(stream):
                c = r["case"]
                fc = f[r["mode"] + "-" + c]
                obs = targets[c]
                j = idx["stations"].index(r["site"])
                np.testing.assert_array_equal(obs["t"], fc["t"])
                sl = BANDS[r["band"]]
                y = obs["y"][sl, j]
                mask = np.isfinite(y)
                if file == "dense":
                    assert mask.mean() >= 0.8
                new = measure(fc, y[mask], mask, sl, j, ["hold", *METHODS])
                assert int(r["n"]) == new["n"]
                for k in ("hold", BASE):
                    for metric in (k, k + "_mae"):
                        assert abs(float(r[metric]) - new[metric]) < 1.0e-6
                row = {k: r[k] for k in ("mode", "case", "band", "site")}
                row.update(n=new["n"], shared=int(r["shared"]))
                if file == "qual":
                    row.update(qual=float(r["qual"]), core=int(r["core"]))
                for k in ("hold", *METHODS):
                    row[k] = new[k]
                    row[k + "_mae"] = new[k + "_mae"]
                rows.append(row)
        batches.append(rows)
    return batches


def report(rows, ref):
    z = (
        summary(rows, METHODS, BASE)
        if ref == "hold"
        else overview(rows, ["qual", *METHODS], "qual")
    )
    for k in METHODS:
        if not rows:
            break
        z[k]["lost"] = sum(
            int(r[BASE] + 1.0e-5 < r[ref] and r[k] + 1.0e-5 >= r[ref]) for r in rows
        )
        z[k]["joint"] = sum(
            int(
                all(
                    np.mean([r[k + m] - r[BASE + m] for r in rows if r["case"] == c])
                    < -1.0e-5
                    for m in ("", "_mae")
                )
            )
            for c in {r["case"] for r in rows}
        )
    return z


def score(folder):
    dense, qual = paired(folder)
    results = {}
    for mode in MODES:
        for band in BANDS:
            items = [r for r in dense if r["mode"] == mode and r["band"] == band]
            for group in ("all", "shared", "CSE", "JER", "EMM", "MAL", "RVB"):
                batch = [
                    r
                    for r in items
                    if group in ("all", r["site"])
                    or (group == "shared" and r["shared"])
                ]
                if not batch:
                    continue
                z = report(batch, "hold")
                results[f"{mode}_{band}_{group}"] = z
                if group == "all":
                    print(
                        mode,
                        band,
                        len(batch),
                        *[
                            f"{z[k]['rmse']:.3f}/{z[k]['mae']:.3f}({z[k]['large']},{z[k]['joint']},{z[k]['lost']})"
                            for k in METHODS
                        ],
                    )
            if band not in ("five", "whole"):
                continue
            for core in (0, 1):
                batch = [
                    r
                    for r in qual
                    if r["mode"] == mode and r["band"] == band and r["core"] >= core
                ]
                results[f"{mode}_{band}_qual{core}"] = report(batch, "qual")
    write_rows(folder / "qual.csv", qual)
    write_rows(folder / "dense.csv", dense)
    (folder / "groups.json").write_text(
        json.dumps(results, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    score(Path(sys.argv[1]))
