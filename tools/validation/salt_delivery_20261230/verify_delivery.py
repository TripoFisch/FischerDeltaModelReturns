"""Score only the signed-off predictors against the 26 existing clocks."""

import csv
import json
from pathlib import Path
import sys

import numpy as np

from deliver import DELAYS, METHODS
from freeze_shape import CACHE, DATES, OLD, PRIOR, controls, digest, read

HERE = Path(__file__).resolve().parent
SCORES = "53340f1748f15998cdbd5279681cdcad80e92557ec751e4812af5d402e2710ac"
MIX = "fb775ca84ff1bc2ec2e7dadadbe2600924416701c20686c714d1117ec8faab1f"
JOINED = "60e0fedd49c519a6a50946102496e23c51f0c4491cb3bbe3c97c9f466b9f615a"


def locked(directory):
    result = {}
    for mode in DELAYS:
        receipts = json.loads((HERE / (mode + ".json")).read_bytes())
        for key, r in receipts.items():
            f = read(directory / (mode + "-" + key + ".npz"), r["forecast"])
            assert f["t"][0] == r["cutoff"] + 900 * (DELAYS[mode] + 1)
            assert np.isfinite(f["mean"][0]).sum() == r["count"]
            result[key, mode] = f
    assert len(result) == 104
    return result


def grade(y, x):
    error = x - y
    assert np.isfinite(error).all()
    return np.sqrt(np.mean(error**2)), np.mean(abs(error))


def overview(items, names, baseline):
    result = {"n": len(items)}
    if not items:
        return result
    base = np.array([r[baseline] for r in items])
    for name in names:
        e = np.array([r[name] for r in items])
        diff = e - base
        stats = dict(
            rmse=round(float(e.mean()), 6),
            wins=int((diff < -1.0e-5).sum()),
            losses=int((diff > 1.0e-5).sum()),
            large=int((diff > 0.05 * base + 1.0e-5).sum()),
        )
        if name + "_mae" in items[0]:
            stats["mae"] = round(float(np.mean([r[name + "_mae"] for r in items])), 6)
            stats["beats_hold"] = sum(int(r[name] + 1.0e-5 < r["hold"]) for r in items)
        result[name] = stats
    return result


def write_rows(file, rows):
    with file.open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def matched(row, j, target, hydro, ref, paired, selection, ok, pred):
    """These archived competitor scores were already paired with this exact target file."""
    assert int(ref["n"]) == row["n"] and row["n"] >= 24
    assert row["case"] in ("oct03", "oct18", "nov02")
    y = target["y"][selection, j][ok]
    raw = target["base"][selection, j][ok]
    model = hydro["hydro"][selection, j][ok]
    out = {k: row[k] for k in ("case", "station", "band", "n")}
    out.update(
        core=int(ref["core"]),
        qual=float(ref["qual"]),
        raw=grade(y, raw)[0],
        hydraulic=grade(y, model)[0],
    )
    assert abs(out["raw"] - float(ref["replay"])) < 1.0e-5
    assert abs(out["hydraulic"] - float(ref["mix_hydro"])) < 1.0e-5
    for name in METHODS:
        out[name] = row[name]
        if name != "hold":
            z = pred[name][selection, j][ok]
            out["pair_" + name] = grade(y, 0.5 * (model + z))[0]
    assert abs(out["pair_mean"] - float(paired["mix_mean"])) < 1.0e-5
    return out


def run(directory):
    forecast = locked(directory)
    index, earlier, _ = controls()
    for name, expected in [
        ("scores.csv", SCORES),
        ("mixed.json", MIX),
        ("joined.csv", JOINED),
    ]:
        assert digest(PRIOR / name) == expected
    mixed = json.loads((PRIOR / "mixed.json").read_bytes())
    with (PRIOR / "scores.csv").open() as stream:
        old = {(r["case"], r["station"], r["band"]): r for r in csv.DictReader(stream)}
    with (PRIOR / "joined.csv").open() as stream:
        paired = {
            (r["case"], r["station"], r["band"]): r
            for r in csv.DictReader(stream)
            if r["cut"] == "actual"
        }
    comparisons, rows, coverage = [], [], {}
    for case in DATES:
        a = index["cases"][case]
        for cut in ("actual", "week"):
            key = case + "-" + cut
            bands = dict(day1=slice(0, 96), five=slice(0, 480))
            if cut == "actual":
                target = read(OLD / "proof" / (case + "-match.npz"), a["target"])
                bands.update(d14=slice(1248, None), whole=slice(None))
            else:
                target = read(
                    CACHE / "cards" / (case + "-week.npz"),
                    earlier[case]["verification"],
                )
                bands["week"] = slice(None)
            times = target["t"]
            if case in ("oct03", "oct18", "nov02") and cut == "actual":
                hydro = read(
                    CACHE / "trace" / (case + "-mixed.npz"), mixed[case]["hash"]
                )
                np.testing.assert_array_equal(hydro["t"], times)
            nominal = forecast[key, "now"]
            for mode in DELAYS:
                f = forecast[key, mode]
                np.testing.assert_array_equal(f["t"][: len(times)], times)
                support = np.isfinite(f["mean"][0])
                before = np.isfinite(nominal["mean"][0])
                coverage[key + "_" + mode] = dict(
                    eligible=int(support.sum()),
                    gained=int((support & ~before).sum()),
                    lost=int((~support & before).sum()),
                )
                for band, selection in bands.items():
                    for j, station in enumerate(index["stations"]):
                        values = target["y"][selection, j]
                        ok = np.isfinite(values)
                        n = int(ok.sum())
                        ref = (
                            old.get((case, station, band)) if cut == "actual" else None
                        )
                        if not support[j] or n < 24:
                            continue
                        r = dict(
                            case=case,
                            group=a["group"],
                            cut=cut,
                            mode=mode,
                            band=band,
                            station=station,
                            n=n,
                        )
                        for name in METHODS:
                            r[name], r[name + "_mae"] = grade(
                                values[ok], f[name][: len(times), j][selection][ok]
                            )
                        if (
                            mode == "now"
                            and ref
                            and ref["qual"]
                            and band in ("five", "whole")
                        ):
                            comparisons.append(
                                matched(
                                    r,
                                    j,
                                    target,
                                    hydro,
                                    ref,
                                    paired[case, station, band],
                                    selection,
                                    ok,
                                    f,
                                )
                            )
                        if n >= 0.8 * len(ok):
                            if before[j]:
                                r["nominal"], _ = grade(
                                    values[ok],
                                    nominal["mean"][: len(times), j][selection][ok],
                                )
                            else:
                                r["nominal"] = None
                            rows.append(r)
    assert len(comparisons) == 42
    scores = {}
    for group, cut, mode, band in sorted(
        {(r["group"], r["cut"], r["mode"], r["band"]) for r in rows}
    ):
        batch = [
            r
            for r in rows
            if (r["group"], r["cut"], r["mode"], r["band"]) == (group, cut, mode, band)
        ]
        z = overview(batch, METHODS, "mean")
        z["aligned"] = overview(
            [r for r in batch if r["nominal"] is not None],
            ["mean", "nominal"],
            "nominal",
        )
        key = "_".join([group, cut, mode, band])
        scores[key] = z
        if band == "day1":
            print(
                key,
                len(batch),
                *[
                    "%.3f/%.3f(%d)" % (z[m]["rmse"], z[m]["mae"], z[m]["large"])
                    for m in METHODS
                ],
            )
    for band in ("five", "whole"):
        for subset in ("all", "core"):
            selection = [
                r
                for r in comparisons
                if r["band"] == band and (r["core"] or subset == "all")
            ]
            names = list(comparisons[0])[5:]
            assert len(selection) == (21 if subset == "all" else 15)
            z = overview(selection, names, "qual")
            scores["qual_" + band + "_" + subset] = z
            print(
                band,
                subset,
                z["n"],
                *(m + " %.2f/%d" % (z[m]["rmse"], z[m]["wins"]) for m in names),
            )
    write_rows(directory / "qual.csv", comparisons)
    write_rows(
        directory / "dense.csv",
        [
            {
                k: round(float(v), 6) if isinstance(v, np.floating) else v
                for k, v in r.items()
            }
            for r in rows
        ],
    )
    for name, data in (("groups", scores), ("support", coverage)):
        (directory / (name + ".json")).write_text(
            json.dumps(data, allow_nan=False, indent=1) + "\n"
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
