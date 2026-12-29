"""Recompute paired errors from July-independent June records."""

import json
import sys
from hashlib import sha256
from math import sqrt
from pathlib import Path


def digest(name):
    return sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def read(name):
    for line in Path(name + ".sha256").read_text().splitlines():
        h, f = line.split("  ", 1)
        assert Path(f).name == f and digest(f) == h, f
    record = json.loads(Path(name + ".json").read_bytes())
    assert record["identity"] == digest(name + ".sha256")
    return record


def rnd(x):
    return round(x, 7)


def summarize(rows, methods, slice_name=None):
    if not rows:
        return None
    count = None
    table = {}
    for m in methods:
        parts = [x["errors"][m] for x in rows]
        if slice_name:
            parts = [q[slice_name] for q in parts]
        n = sum(q["n"] for q in parts)
        if count is None:
            count = n
        assert n == count and count > 0
        table[m] = rnd(sqrt(sum(t["sse"] for t in parts) / n))
    return {"readings": count, "n_launches": len(rows), "error": table}


def diagnostics(records, methods):
    primary = {k: v["primary"] for k, v in records.items() if "errors" in v["primary"]}
    rows = list(primary.values())
    clocks = next(iter(records.values()))
    counts = {
        k: sum(k in q and "errors" in q[k] for q in records.values()) for k in clocks
    }
    if not rows:
        return {"supports": counts}
    result = {
        "counts": counts,
        "totals": summarize(rows, methods),
        "early_late": {
            k: summarize(rows, methods, k) for k in ("week2", "lastday", "low", "high")
        },
        "subset": {
            d: summarize([v for key, v in primary.items() if d in key], methods)
            for d in ("9414290", "9414750", "2023", "2024")
        },
        "stress": {
            k: summarize([v[k] for v in records.values() if "errors" in v[k]], methods)
            for k in clocks
        },
    }
    coverage = list(primary)
    degree = {}
    for m in methods:
        degree[m] = {
            k: rnd(
                sum(abs(x["errors"][m]["degree"][k] - x["exposure"][k]) for x in rows)
            )
            for k in ("hot", "cold", "above24")
        }
    result["degree"] = degree
    outcomes = {}
    for m in methods:

        def win(q, method=m):
            return bool(
                q
                and all(
                    q["error"][method] < q["error"][v]
                    for v in ("short", "fortnight24", "slow")
                )
            )

        details = {
            k: {
                q: rnd(v["errors"][m]["rmse"] - v["errors"][q]["rmse"])
                for q in ("last", "short", "fortnight24", "slow", "ocean", "storage")
            }
            for k, v in primary.items()
        }
        worst2 = rnd(
            max(
                v["errors"][m]["week2"]["rmse"] - v["errors"]["short"]["week2"]["rmse"]
                for v in rows
            )
        )
        guards = {
            "all_sites": len(coverage) == 4,
            "pooled": win(result["totals"]),
            "week2": win(result["early_late"]["week2"]),
            "each_area": all(win(r) for r in result["subset"].values()),
            "hold": all(d["last"] < 0 for d in details.values()),
            "worst": max(worst2, max(d["short"] for d in details.values())) <= 0.1,
            "exposures": all(degree[m][k] <= degree["short"][k] for k in degree[m]),
            "stress": all(win(v) for v in result["stress"].values() if v),
        }
        outcomes[m] = {
            "checks": guards,
            "passed": all(guards.values()),
            "worst_week2_short": worst2,
            "difference": details,
        }
    result["pairs"] = outcomes
    return result


def check():
    data = read("transfer")
    for q in data["results"].values():
        for row in q.values():
            if row["support"]["eligible"]:
                assert (
                    row["checks"]["hidden_change_C"] == 0.0
                    and row["checks"]["max_energy_C"] < 1.0e-8
                )
    evidence = read("issued")
    files = read("water")["records"]
    inventory = read("inventory")
    assert len(files) == len(inventory["records"]) == len(evidence["cases"]) == 4
    assert all(
        r["status"] == 200 and r["complete"] and r["bytes"] <= 5_000_000 for r in files
    )
    for v in evidence["cases"].values():
        assert v["seconds_before_launch"] > 0 and v["lead_hours"][-1] == 336
        assert len(v["raw_hours"]) == 44 and max(v["raw_hours"]) == 336
        assert all(
            w["modified"] <= v["launch"] and w["index_modified"] <= v["launch"]
            for w in v["receipts"]
        )
    return {
        "evidence": digest("transfer.json"),
        "comparison": diagnostics(data["results"], data["methods"]),
    }


if __name__ == "__main__":
    result = check()
    if sys.argv[1:] == ["--record"]:
        with Path("scores.json").open("x") as f:
            f.write(json.dumps(result, allow_nan=False, indent=1) + "\n")
    else:
        assert (
            not sys.argv[1:] and json.loads(Path("scores.json").read_bytes()) == result
        )
    q = result["comparison"]
    print("Support", q.get("counts", q.get("supports")))
    if "totals" in q:
        print("14-day temperatures", q["totals"])
        print("Passing", [k for k, v in q["pairs"].items() if v["passed"]])
