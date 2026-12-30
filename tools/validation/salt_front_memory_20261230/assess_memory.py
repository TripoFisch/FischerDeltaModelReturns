"""Verify all locked predictions together before opening the paired measurements."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import parcel_memory as memory
from freeze_shape import OLD, controls, read
from front import CASES
from grade_transfer import FIRST, summary
from verify_delivery import grade, overview, write_rows

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent / "salt_phase_trust_20261230"
FOCUS = ("CSE", "JER", "EMM", "RVB", "ANH", "PCT", "SSI", "HUN")
WINDOW = {
    "five": slice(0, 480),
    "whole": slice(None),
    "late": slice(480, None),
    **{f"d{i + 1}": slice(i * 96, (i + 1) * 96) for i in range(14)},
}


def previous(name):
    with (PHASE / (name + ".csv")).open() as f:
        return {
            (r["case"], r["site"], r.get("band") or "d" + r["day"]): r
            for r in csv.DictReader(f)
        }


def compare(r, ref):
    assert r["n"] == int(ref.get("n") or ref["readings"])
    for key in ("continuous", "pair_continuous"):
        for metric in (key, key + "_mae"):
            assert abs(float(ref[metric]) - r[metric]) < 1.0e-6


def measure(f, y, ok, sl, j, methods):
    a = f["station"][sl, j][ok]
    row = {"n": int(ok.sum()), "slots": len(ok)}
    for key in methods:
        x = f[key.removeprefix("pair_")][sl, j][ok]
        if key.startswith("pair_"):
            x = 0.5 * (x + a)
        assert np.isfinite(x).all() and x.min() >= 0
        row[key], row[key + "_mae"] = grade(y, x)
        row[key + "_bias"] = float(np.mean(x - y))
    return row


def evaluate(folder, study=memory, directory=HERE):
    receipt = json.loads((directory / "receipts.json").read_bytes())
    parent = json.loads((PHASE / "receipts.json").read_bytes())
    forecasts = {}
    for case in CASES:
        assert receipt[case]["prior"] == parent[case]["lock"]
        forecasts[case] = read(folder / (case + ".npz"), receipt[case]["lock"])
    index = controls()[0]
    prior = previous("dense")
    daily = previous("daily")
    qual = previous("qual")
    names = ("continuous", *study.NAMES)
    pairs = ["pair_" + n for n in names]
    methods = ["hold", "station", "raw", *names, *pairs]
    rows = []
    rivals = []
    for case, f in forecasts.items():
        obs = read(
            OLD / "proof" / (case + "-match.npz"), index["cases"][case]["target"]
        )
        np.testing.assert_array_equal(obs["t"], f["t"])
        np.testing.assert_array_equal(obs["base"], f["raw"])
        for band, sl in WINDOW.items():
            for j, site in enumerate(index["stations"]):
                key = case, site, band
                y = obs["y"][sl, j]
                ok = np.isfinite(y)
                dense = ok.mean() >= 0.8
                if not np.isfinite(f["station"][0, j]) or not (dense or key in qual):
                    continue
                r = {
                    "case": case,
                    "site": site,
                    "band": band,
                    **measure(f, y[ok], ok, sl, j, methods),
                }
                if key in qual:
                    rival = qual.pop(key)
                    compare(r, rival)
                    rivals.append(
                        {**r, "core": int(rival["core"]), "qual": float(rival["qual"])}
                    )
                if not dense:
                    continue
                if band.startswith("d"):
                    compare(r, daily.pop(key))
                if band in ("five", "whole", "d1", "d14"):
                    compare(r, prior.pop((case, site, "one" if band == "d1" else band)))
                rows.append(r)
    assert not prior and not daily and not qual and len(rivals) == 42
    groups = {}
    for band in WINDOW:
        part = [r for r in rows if r["band"] == band]
        splits = (
            ("all", "earlier", "transfer", *CASES, *FOCUS)
            if band in ("d1", "five", "whole", "late", "d14")
            else ("all",)
        )
        for group in splits:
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
            if not batch:
                continue
            z = summary(batch, methods, "pair_continuous")
            for key in methods:
                z[key]["bias"] = float(np.mean([r[key + "_bias"] for r in batch]))
                z[key]["hold_margin"] = float(
                    np.mean([r[key] - r["hold"] for r in batch])
                )
            z["unpaired"] = summary(batch, names, "continuous")
            groups[band + "_" + group] = z
            if group == "all" or (band in ("five", "whole") and group in FOCUS[:4]):
                print(
                    band,
                    group,
                    len(batch),
                    *[
                        f"{z[k]['rmse']:.3f}/{z[k]['mae']:.3f}({z[k]['large']},{z[k]['case_wins']},{z[k]['beats_hold']})"
                        for k in pairs
                    ],
                )
        if band in ("five", "whole"):
            for group in ("all", "core"):
                selected = [
                    r
                    for r in rivals
                    if r["band"] == band and (group == "all" or r["core"])
                ]
                assert len(selected) == (21 if group == "all" else 15)
                z = overview(selected, ["qual", *methods], "qual")
                for k in methods:
                    z[k]["margin"] = float(
                        np.mean([r[k] - r["qual"] for r in selected])
                    )
                    z[k]["lost_wins"] = sum(
                        int(
                            r[k] >= r["qual"] - 1e-5
                            and r["pair_continuous"] < r["qual"] - 1e-5
                        )
                        for r in selected
                    )
                groups[band + "_qual_" + group] = z
                print(
                    band,
                    "QUAL",
                    group,
                    *[f"{z[k]['rmse']:.3f}/{z[k]['wins']}" for k in ("qual", *pairs)],
                )
    write_rows(folder / "qual.csv", rivals)
    write_rows(
        folder / "scores.csv",
        [r for r in rows if r["band"] in ("five", "whole", "late", "d1", "d14")],
    )
    (folder / "groups.json").write_text(
        json.dumps(groups, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
