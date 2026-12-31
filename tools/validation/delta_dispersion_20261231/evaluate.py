"""Open verification observations only after the forecast digest has been locked."""

import argparse
import csv
import json
import math
from contextlib import closing
from pathlib import Path

from assess import save
from fdmr_runner import contest
from seal import FOCUS, PARAM, digest
from verify_time import scores

SEAL = "accf509dd495c07b7f0b755eda7fa841e7d561f0b2d799f361bbea5ce8a1f71c"
CONTROL = Path(__file__).resolve().parent.parent / "salt_slow_20261231"
BANDS = ("full", "day14", "late", "newest", "newestAll")
TESTS = ("open", "pool", "ratio", "store")


def reproduce(rows, path):
    keys = ("block", "model") + (
        ("source", "site") if path.name == "stations.csv" else ()
    )

    def key(r):
        return tuple(r[k] for k in keys)

    with path.open(encoding="utf-8-sig") as f:
        old = {key(r): r for r in csv.DictReader(f) if r["variable"] == PARAM}
    recovered = {key(r): r for r in rows if r["model"] not in TESTS}
    assert old.keys() == recovered.keys()
    for k, orig in old.items():
        for field, v in recovered[k].items():
            prior = orig[field]
            if isinstance(v, float):
                assert math.isclose(v, float(prior), rel_tol=1e-12, abs_tol=1e-10)
            else:
                assert ("" if v is None else str(v)) == prior
    return len(old)


def compare(rows, summary):
    lookup = {(r["block"], r["site"], r["model"]): r for r in rows}
    totals = {(r["block"], r["model"]): r for r in summary}
    checks = []
    for (block, model), r in totals.items():
        control = totals[block, "strictTrend"]
        sites = sorted(k[1] for k in lookup if k[0] == block and k[2] == model)
        assert len(sites) == r["stations"]
        peers = [lookup[block, site, "strictTrend"] for site in sites]
        values = [lookup[block, site, model] for site in sites]
        assert [(s["site"], s["starts"], s["pairs"]) for s in peers] == [
            (s["site"], s["starts"], s["pairs"]) for s in values
        ]
        wins = sum(c["rmse"] < a["rmse"] for a, c in zip(peers, values))
        loss = sum(c["rmse"] > a["rmse"] for a, c in zip(peers, values))
        r["wins_strict"] = wins
        r["losses_strict"] = loss
        r["ties_strict"] = len(sites) - wins - loss
        r["over10"] = "|".join(
            c["site"] for a, c in zip(peers, values) if c["rmse"] > 1.1 * a["rmse"]
        )
        r["rmse_change"] = r["rmse"] - control["rmse"]
        r["mae_change"] = r["mae"] - control["mae"]
    full = {
        k[1]: r for k, r in lookup.items() if k[0] == "full" and k[2] == "strictTrend"
    }
    for name in TESTS:
        r = totals["full", name]
        criteria = {
            "name": name,
            "median": r["rmse_change"] < 0,
            "pooled": r["mae_change"] < 0,
            "protect": not r["over10"],
            "adequate": all(full[s]["starts"] >= 5 for s in FOCUS),
            **{s: lookup["full", s, name]["rmse"] < full[s]["rmse"] for s in FOCUS},
            **{b: totals[b, name]["rmse_change"] <= 0 for b in BANDS[1:]},
        }
        criteria["passes"] = all(v for k, v in criteria.items() if k != "name")
        checks.append(criteria)
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("run", type=Path)
    args = p.parse_args()
    receipt = json.loads((args.run / "receipt.json").read_bytes())
    assert digest(args.run / "forecast.jsonl") == receipt["forecasts"] == SEAL
    assert digest(args.run / "weights.json") == receipt["weights"]
    with (
        closing(contest._read_only(args.store / "ledger/sf-bay-delta.sqlite")) as db,
        closing(contest._read_only(args.store / "fdmr.sqlite")) as obs,
    ):
        (rows, summary), audit = scores(args.run / "forecast.jsonl", db, obs)
    print(
        "Control rows",
        reproduce([r for r in rows if "/" not in r["block"]], CONTROL / "stations.csv"),
        reproduce(summary, CONTROL / "summary.csv"),
    )
    assert sum(v["starts"] for v in audit.values()) == 531
    checks = compare(rows, summary)
    save(args.run / "checks.csv", checks)
    save(args.run / "summary.csv", summary)
    save(args.run / "stations.csv", rows)
    save(
        args.run / "focus.csv",
        [r for r in rows if r["block"] in BANDS and r["site"] in FOCUS],
    )
    print("Evaluated", len(rows), "station rows and", len(summary), "summaries")


if __name__ == "__main__":
    main()
