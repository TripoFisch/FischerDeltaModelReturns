"""Recompute the public Sugar Cut comparisons with only the standard library."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit():
    model = read("entrance-lock.json")
    other = read("hydro-lock.json")
    network = read("crossing.json")
    queries = read("retrieval.json")
    assert sha(HERE / "entrance-lock.json") == other["own"] == queries["lock"]
    assert sha(HERE / "hydro_pair.py") == other["code"]
    for name, value in model["inputs"].items():
        p = (HERE.parent / "delta_channel_sampling_20261231" if name in {"seal.py", "sealed.json"} else HERE)
        assert sha(p / name) == value
    assert len(queries["responses"]) == 48
    for item in queries["responses"].values():
        assert item["received"] > model["sealed"]
        assert len(item["sha256"]) == 64
    for item in network["axes"].values():
        assert item["channel"] == 183 and item["approach"] == [194, 820]
        assert item["offset_m"] < 100 < item["nearby"][1][1]
        assert .16 < item["fraction"] < .18 and (item["up"], item["down"]) == (149, 58)
    assert network["primary"]["mid"]["status"] == "accepted"
    assert network["fine"]["supplement"]["planes"]["mid"]["status"] == "accepted"
    quality = read("coverage.json")["starts"]
    assert len(model["runs"]) == len(other["runs"]) == 6 and len(other["inputs"]) == 2
    for case, sealed in model["runs"].items():
        pair = other["runs"][case]
        assert all(pair[field] == sealed[field] for field in ("issue", "end", "targets"))
        source = other["inputs"][pair["source"]]
        assert source["files"] == 53 and source["version"] == "v8.5.1"
        assert source["time_start"] < sealed["issue"] < sealed["end"] <= source["time_end"]
        assert sealed["max_storage_error_m3s"] < .001 and sealed["max_junction_error_m3s"] < .001
        assert sealed["relative_inventory_residual"] < 1e-7
        assert quality[case]["wdl_clock"]["verified"]
        assert all(not k["disagreement"] for k in quality[case]["cdec"].values())
    with (HERE / "paired.csv").open() as f:
        rows = list(csv.DictReader(f))
    views = {(r["case"], r["source"], r["signal"], r["solver"]): r for r in rows}
    assert len(views) == len(rows) == 159
    for row in rows:
        assert row["eligible"] == str(int(row["n"]) >= 24 and int(row["hours"]) >= .8 * int(row["expected"]))
        assert math.isclose(float(row["rms"])**2, float(row["variation"])**2 + float(row["sustained"])**2)
        assert math.isclose(float(row["estimate"]) - float(row["observed"]), float(row["bias"]), abs_tol=1e-8)
        if row["solver"] != "sturgeon":
            control = views[row["case"], row["source"], row["signal"], "sturgeon"]
            assert all(row[k] == control[k] for k in ("observed", "hours", "expected", "eligible", "n"))
    scores = read("scores.json")
    for source, fields in scores.items():
        for signal, summary in fields.items():
            acts = [r for r in rows if r["source"] == source and r["signal"] == signal
                    and r["eligible"] == "True" and r["solver"] == "sturgeon"]
            assert len(acts) == summary["cases"]
            assert sum(int(x["n"]) for x in acts) == summary["pairs"]
            for key in ("rms", "variation", "sustained", "bias"):
                assert math.isclose(mean(float(r[key]) for r in acts), summary[key], abs_tol=1e-9)
            for solver in ("dsm2", "hold"):
                against = [(float(r["rms"]), float(views[r["case"], source, signal, solver]["rms"])) for r in acts
                           if (r["case"], source, signal, solver) in views]
                if not against:
                    assert solver not in summary
                    continue
                ref = summary[solver]
                assert len(against) == ref["cases"] and sum(x < y for x, y in against) == ref["wins"]
                assert math.isclose(mean(x for x, _ in against), ref["sturgeon"])
                assert math.isclose(mean(y for _, y in against), ref["reference"])
                assert sum(x < .95 * y for x, y in against) == ref["wins5"]
                assert sum(x > 1.05 * y for x, y in against) == ref["losses5"]
    assert scores["cdec"]["flow"]["dsm2"]["cases"] == 4
    assert scores["wdl"]["flow"]["dsm2"]["cases"] == 2
    assert "dsm2" not in scores["cdec"]["ec"]
    print("Verified 48 CDEC receipts, two HYDRO archives, six starts, 159 rows and all comparisons.")


if __name__ == "__main__":
    audit()
