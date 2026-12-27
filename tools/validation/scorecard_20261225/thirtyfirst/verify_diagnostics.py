"""Validate compact Old River budget receipts and matched slough variability."""

import csv
import io
import math
from pathlib import Path
import statistics
import zipfile

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def verify_budget():
    rows = read("old-river-exchange.csv")
    first = [r for r in rows if r["from_hours"] == "0"]
    assert [int(r["start_dec_2026"]) for r in first] == [11, 12, 13, 14, 20, 21, 22, 23, 24, 25]
    for r in rows:
        v = {k: float(n) for k, n in r.items()}
        delta = v["end_ec"] - v["start_ec"]
        expected = sum(v[k] for k in ("node_72", "node_97", "other_nodes", "volume_residual", "mass_residual"))
        assert math.isclose(delta, expected, abs_tol=1e-7)
        for node, a, b in (("72", "82", "217"), ("97", "114", "115")):
            total = v["incoming_" + a] + v["incoming_" + b] + v["local_" + node] + v["export_" + node]
            assert math.isclose(v["node_" + node], total, abs_tol=1e-7)
            if v["from_hours"] == 0:
                assert total > 0
    means = {k: statistics.mean(float(r[k]) for r in first) for k in first[0]}
    print("First 24 hours", means["end_ec"] - means["start_ec"], means["node_72"], means["node_97"])
    print("Export at 72 and incoming 115", means["export_72"], means["incoming_115"])


def verify_water():
    results = read("sutter-common.csv")
    assert len(results) == 18
    with zipfile.ZipFile(ROOT / "water-trials.zip") as archive:
        for case, period in (("dec02", "5-10"), ("dec20", "15-25")):
            data = {k: {} for k in ("SUT", "SSS", "SDC")}
            for r in csv.DictReader(io.StringIO(archive.read(case + ".csv").decode())):
                if r["site"] in data and r["field"] == "flow":
                    data[r["site"]][int(r["time"])] = r
            times = sorted(set.intersection(*(set(d) for d in data.values())))
            for site, values in data.items():
                for label, col in (("gauge", "observation"), ("sturgeon", "base"), ("dsm2", "dsm2")):
                    a = [float(values[t][col]) for t in times]
                    [result] = [r for r in results if r["days_dec_2026"] == period
                                and r["site"] == site and r["series"] == label]
                    assert len(a) == int(result["pairs"])
                    assert math.isclose(statistics.mean(a), float(result["mean_m3_s"]))
                    assert math.isclose(statistics.pstdev(a), float(result["standard_deviation_m3_s"]))
            print(period, len(times), "common times")


if __name__ == "__main__":
    verify_budget()
    verify_water()
