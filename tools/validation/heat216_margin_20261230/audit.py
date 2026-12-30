"""Check the public forecast summaries without a private gauge database."""

import hashlib
import json
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import judge


def load(name):
    return json.loads((HERE / name).read_bytes())


def assess_2026():
    for study in [
        "margin",
        "cycles",
        "ebb",
        "coherent",
        "dissent",
        "kinship",
        "attribution",
        "dropout",
        "lateness",
    ]:
        judge.check(study)
    late = load("delay.json")
    assert late["leads"] == {
        "all": 50345,
        "hour_1": 156,
        "day_1": 3587,
        "days_2_7": 22081,
        "days_8_14": 24677,
        "day_14": 3256,
    }
    for entry in late["receipts"].values():
        assert entry["mismatch"] < 1.0e-8
        assert all(v["strict_receipts"] == 0 for v in entry["availability"].values())
    for case in late["delays"].values():
        assert judge.judge(case["rows"]) == case["results"]
        assert case["results"]["checks"]["plain"]["passed"]
    outage = load("outages.json")["retained"]
    assert len(outage) == 42
    for stations, record in outage.items():
        if len(stations.split()) == 3:
            assert (
                record["eligible"] == 0
                and record["values"]["plain"] == record["values"]["pair"]
            )
        else:
            assert record["tests"]["plain"]["passed"]
    perm = load("relabelled.json")
    raw = perm["scores_C"]
    assert len(raw) == 7 and all(len(j) == 720 for j in raw)
    for i, band in enumerate(("all", "days_8_14")):
        vals = [mean(row[j][i] for row in raw) for j in range(720)]
        assert abs(vals[0] - perm["results"][band]["correct"]) < 1.0e-10
        assert (
            sum(x <= vals[0] for x in vals[1:])
            == perm["results"][band]["at_least_as_good"]
        )


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assess_2024():
    source = HERE.parent / "bay_hybrid_20261228"
    old = json.loads((source / "memory-verification.json").read_bytes())["2024"][
        "groups"
    ]
    for study in ("transfer", "response", "earned"):
        packet = load(study + ".json")
        meta = packet["metadata"]
        for filename, sha in meta["inputs"].items():
            assert digest(source / filename) == sha
        assert digest(HERE / "shadow.py") == meta["shadow"]
        for group, report in packet["results"].items():
            table = report["metrics"]
            for key, line in table.items():
                assert len({(v["days"], v["hours"]) for v in line.values()}) == 1
                if not (key in ("all", "spaced") or key.startswith("day_")):
                    continue
                control = old[group]["spaced" if key == "spaced" else "all"]
                ref = control["full" if key in ("all", "spaced") else key[4:]]["error"]
                for m in ("hold", "guard", "confidence"):
                    assert line[m]["days"] == ref[m]["n"]
                    assert all(
                        abs(line[m][k] - ref[m][k]) < 1.0e-8
                        for k in ("rmse", "mae", "bias")
                    )
            for candidate, expected in report["checks"].items():
                base = "guard" if candidate == "pooled_guard" else "confidence"
                parts = [k for k in table if k.startswith(("month_", "station_"))]

                def gain(k, name=candidate, reference=base, data=table):
                    return data[k][reference]["rmse"] - data[k][name]["rmse"]

                checks = {
                    "overall_week_two_final": all(
                        table[k][candidate][v] < table[k][m][v]
                        for m in ("hold", base)
                        for k in ("all", "week_two", "day_14")
                        for v in ("rmse", "mae", "hourly")
                    ),
                    "spaced": gain("spaced") > 0,
                    "stations": sum(
                        gain(k) > 0 for k in parts if k.startswith("station_")
                    )
                    >= 4,
                    "worst_group": all(
                        table[k][candidate]["rmse"] <= 1.05 * table[k][base]["rmse"]
                        for k in parts
                    ),
                    "omissions": all(
                        gain(k) > 0 for k in table if k.startswith("without_")
                    ),
                }
                assert checks == expected["criteria"]
                assert (
                    all(checks.values()) == expected["passed"]
                    and not expected["passed"]
                )
                assert (
                    gain("without_" + expected["largest_station"])
                    == expected["without_largest"]
                )
            print(
                study, group, {k: round(v["rmse"], 6) for k, v in table["all"].items()}
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    assess_2026()
    assess_2024()
    print("Reproduced 12 sets of summary checks.")
