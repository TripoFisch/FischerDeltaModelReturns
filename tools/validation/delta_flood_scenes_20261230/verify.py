"""Check physics budgets, provenance and local weather sensitivity offline."""

import csv
import sys
from datetime import date, timedelta
from pathlib import Path

from address import save
from fields import PAIRS, PARTIAL, read
from forcing import AREA, receipts, total
from frame import MID
from point import URL
from precip import HERE, digest


def local_weather(folder):
    path = folder / "daymet.csv"
    assert (
        digest(path)
        == "f6472f0f6afd42262605822b66b5a43bc59e45d4deec93e9a95ab844e5d0dcd8"
    )
    lines = path.read_text().splitlines()
    assert "38.23" in lines[0] and "-121.48" in lines[0]
    assert "10.3334/ORNLDAAC/2129" in lines[5]
    assert lines[6] == "year,yday,prcp (mm/day)"
    recorded = {}
    for idx, row in enumerate(csv.reader(lines[7:]), 1):
        assert int(row[0]) == 1986 and int(row[1]) == idx
        v = float(row[2])
        assert 0 <= v < 1000
        recorded[date(1986, 1, 1) + timedelta(days=idx - 1)] = v
    assert len(recorded) == 365
    history = receipts()["majority"]
    interval = {}
    for shift in (-1, 0, 1):
        sums = [total(recorded, a, b, shift) for a, b in PAIRS]
        rates = []
        for k, (_, end) in enumerate(PAIRS):
            hours = history[end]["folds"][0]["inputs"]["elapsed_s"]
            rates.append(sums[k] * 0.001 * AREA / hours)
        before = [
            f["inputs"]["rates"]["volume"]["rate"]
            for f in history[PAIRS[0][1]]["folds"]
        ]
        after = [
            f["inputs"]["rates"]["volume"]["rate"]
            for f in history[PAIRS[1][1]]["folds"]
        ]
        refill = total(recorded, PARTIAL[0], MID, shift)
        interval[str(shift)] = {
            "mm": sums,
            "contribution_m3_s": rates,
            "refill_mm": refill,
            "refill_whole_m3": refill * 0.001 * AREA,
            "remaining_change_m3_s": [
                b + rates[1] - a - rates[0] for a, b in zip(before, after, strict=True)
            ],
        }
    return {"url": URL, "sha256": digest(path), "citation": lines[5], "tests": interval}


def main(folder):
    for report in ("checks", "pressure", "thermal", "lift"):
        for k, h in read(HERE / (report + ".json"))["sha256"].items():
            assert digest(HERE / k) == h
    pressure = read(HERE / "pressure.json")
    stats = []
    passes = []
    for intervals in pressure["cases"].values():
        for modes in intervals.values():
            for trial in modes.values():
                for targets in trial["rules"].values():
                    assert len(targets["combined"]) == 9
                    for k, agg in targets["combined"].items():
                        if k != "fixed":
                            passes.append(agg["gain_both"])
                        error = 0
                        for fold in targets["folds"]:
                            p = fold["runs"][k]
                            error += p["score"]["error"]
                            stats.append(p["residual_m3"])
                            assert min(p["remaining_m3"], p["released_m3"]) >= 0
                        assert error == agg["error"]
    assert len(stats) == 144 and max(stats) < 1e-5 and not all(passes)
    thermal = read(HERE / "thermal.json")
    for series in thermal["results"].values():
        for record in series.values():
            for name in ("lwir", "trad"):
                r = record[name]
                assert (
                    sum(x["disputed"] for x in r["halves"])
                    == record["counts"]["thermal_disputes"]
                )
    weather = local_weather(folder)
    print(weather["tests"])
    stages = read(HERE / "stage.json")["observed"]
    print(
        "stage",
        [
            (
                v["valid"],
                v["minimum_m"],
                [f["0.3"]["linear_volume"]["positive_hours"] for f in v["folds"]],
            )
            for v in stages.values()
        ],
    )
    print("budget", len(stats), max(stats))
    save(
        HERE / "verified.json",
        {
            "weather": weather,
            "forward_budgets": len(stats),
            "max_volume_error_m3": max(stats),
            "sha256": {
                k: digest(HERE / k)
                for k in (
                    "point.md",
                    "point.py",
                    "verify.py",
                    "pressure.json",
                    "lift.json",
                    "thermal.json",
                    "checks.json",
                )
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[2]))
