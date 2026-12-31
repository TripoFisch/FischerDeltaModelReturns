"""Score the sealed estimates against each other on the original matches."""

import argparse
import csv
import json
from collections import defaultdict
from math import isclose
from pathlib import Path
from statistics import median
from unittest.mock import patch

import score_salt
from salt_edge import METHODS, b, digest

LOCK = "76e782117b0cd7dc817fe9599cc0e707e2f99734448ce58748ba3cfd4cee6edd"
Q = "specific_conductance"
HERE = Path(__file__).resolve().parent


def run(sample, out, methods=METHODS):
    data = defaultdict(list)
    for row, day, obs, target, err in sample:
        old = err.get("excess", err["issued"])
        preds = out[row["issue"], row["site"], row["param"]]
        i = row["index"][target]
        y = row["forecast"]["issued"][i] - err["issued"]
        ref = row["forecast"].get("excess", row["forecast"]["issued"])[i]
        for m in methods:
            if target >= row["pub"] + 50 * 3600:
                assert preds[m][i] == ref
        errors = {"issued": err["issued"], "DSM2": err["DSM2"], "excess": old}
        errors.update(
            {
                m: old + (preds[m][i] - ref) if preds[m][i] != ref else old
                for m in methods
            }
        )
        assert isclose(y + err["issued"], row["forecast"]["issued"][i], abs_tol=1e-8)
        for w in score_salt.bands(row, day, obs, target):
            if w.startswith("d") and w not in ("d01", "d02", "d14"):
                continue
            data[row["param"], w, "all", row["site"]].append(errors)
            if "hold" in err:
                data[row["param"], w, "eligible", row["site"]].append(
                    {**errors, "hold": err["hold"]}
                )
    previous = HERE.parent / "delta_river_turnover_20261231/stations.csv"
    with previous.open() as f:
        table = {
            (v["quantity"], v["window"], v["view"], v["site"]): v
            for v in csv.DictReader(f)
            if v["method"] == "excess"
        }
    # The earlier station export reported day two and exact later windows
    # only at the two upstream gauges. Rebuild all remaining controls too.
    with patch.object(score_salt, "TRIALS", ("six", "excess")):
        baseline, _ = score_salt.score(sample)
    for old in baseline:
        if old["method"] != "excess":
            continue
        key = old["quantity"], old["window"], old["view"], old["site"]
        if key in table:
            assert (
                int(table[key]["pairs"]) == old["pairs"]
                and float(table[key]["rmse"]) == old["rmse"]
            )
        else:
            table[key] = old
    stations = []
    group = defaultdict(list)
    for key, rows in sorted(data.items()):
        q, w, v, s = key
        masked = {k: score_salt.rms([r[k] for r in rows]) for k in rows[0]}
        assert len(rows) == int(table[key]["pairs"]) and masked["excess"] == float(
            table[key]["rmse"]
        )
        for m in methods:
            label = {"quantity": q, "window": w, "view": v, "station": s, "method": m}
            record = {
                **label,
                "pairs": len(rows),
                "changed": sum(r[m] != r["excess"] for r in rows),
                "rmse": masked[m],
                "previous": masked["excess"],
                "issued": masked["issued"],
                "DSM2": masked["DSM2"],
                "hold": masked.get("hold"),
            }
            stations.append(record)
            group[q, w, v, m].append(record)
    summary = []
    for (q, w, v, m), sites in sorted(group.items()):
        result = {
            "quantity": q,
            "window": w,
            "view": v,
            "method": m,
            "sites": len(sites),
            "pairs": sum(r["pairs"] for r in sites),
            "changed": sum(r["changed"] for r in sites),
            "trial": median(r["rmse"] for r in sites),
        }
        for peer in ("previous", "issued", "DSM2", "hold"):
            supported = sites[0][peer] is not None
            result[peer] = median(r[peer] for r in sites) if supported else None
            result["wins_" + peer] = (
                sum(r["rmse"] < r[peer] for r in sites) if supported else None
            )
            result["ties_" + peer] = (
                sum(r["rmse"] == r[peer] for r in sites) if supported else None
            )
        for site in ("FPT", "MSD"):
            result[site + "_change"] = next(
                (r["rmse"] - r["previous"] for r in sites if r["station"] == site), None
            )
        summary.append(result)
    return stations, summary


def main(methods=METHODS, lock=LOCK):
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("store", "prior", "root"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    f = a.root / "edge.jsonl"
    assert (
        digest(f) == lock == json.loads((a.root / "edge.json").read_bytes())["sha256"]
    )
    out = {}
    for line in f.open():
        r = json.loads(line)
        key = r["issue"], r["site"], r["param"]
        assert key not in out
        out[key] = r["changes"]
    assert len(out) == 875
    with patch.object(score_salt, "PIN", b.PIN):
        sample = score_salt.recover(a.store, a.prior)
    assert score_salt.reproduce(sample) == 56418
    stations, summary = run(sample, out, methods)
    for label, items in (("station", stations), ("summary", summary)):
        score_salt.save(a.root / (label + ".csv"), items)
    for name in methods:
        v = {
            s["window"]: s
            for s in summary
            if s["method"] == name and s["quantity"] == Q and s["view"] == "all"
        }
        assert v["d14"]["changed"] == 0
        gates = [
            v[k]["trial"] < v[k]["previous"]
            and v[k]["wins_previous"] * 2 > v[k]["sites"]
            and max(v[k][s + "_change"] for s in ("FPT", "MSD")) < 0
            for k in ("d01", "late", "latest")
        ]
        print(name, gates, [v[k]["trial"] <= v[k]["previous"] for k in ("d02", "full")])


if __name__ == "__main__":
    main()
