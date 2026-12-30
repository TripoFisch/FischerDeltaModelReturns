"""Provisional point temperature scores. Never include RRI in mapped averages."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_pondchannels import check_capture, load, tally


def inspect(folder):
    x = check_capture(folder, "rritemp")
    primary = load(ROOT / "pondchannels.json")
    registered = load(ROOT / "harbortrend.json")
    assert not load(ROOT / "rri-checks.json")["passes"]
    counts = {}
    total = {}
    for d, r in x["issues"].items():
        old = primary["issues"][d]
        assert r["issue"] == old["issue"] and r["certified"] == old["certified"]
        assert r["drivers"] == registered["inputs"][d]
        assert 20 not in set(r["thermal_donors"] + r["routine_peers"])
        s = old["stations"]["RRI"]
        for k, v in r["sample"].items():
            assert v == s[k]
        whole = r["bands"]["all"]
        assert (
            whole["n"] == s["n"]
            and whole["rmse"]["channel"] == s["bands"]["all"]["rmse"]["control"]
        )
        for p, account in r["decomposition"].items():
            assert math.isclose(account["sse"], whole["n"] * whole["rmse"][p] ** 2)
            assert math.isclose(account["sse"], account["daily"] + account["variation"])
            v = total.setdefault(p, [0.0, 0.0])
            v[0] += account["daily"]
            v[1] += account["sse"]
        for name, num in {
            **r["quality"],
            **r["arrival"],
            "missing_quarters": r["missing_quarters"],
        }.items():
            counts[name] = counts.get(name, 0) + num
    fields = next(iter(x["issues"].values()))["bands"]
    results = {
        q: tally(
            {(d, "RRI"): r["bands"][q] for d, r in x["issues"].items() if r["bands"][q]}
        )
        for q in fields
    }
    rates = {}
    for k in results["all"]["equal"]:
        if k in ("hold", "channel"):
            continue

        def better(v, key=k):
            return v[key] < min(v["channel"], v["hold"])

        n = sum(better(v) for v in results["all"]["start"].values())
        metrics = {
            field: better(results[field]["equal"])
            for field in ("all", "days_8_14", "changes")
        }
        metrics["omissions"] = all(
            better(v) for v in results["all"]["omit_start"].values()
        )
        rates[k] = {
            "wins": n,
            "metrics": metrics,
            "passes": n >= 5 and all(metrics.values()),
        }
    return {
        "totals": counts,
        "daily_share": {k: a / b for k, (a, b) in total.items()},
        "criteria": rates,
        "results": results,
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = inspect(ROOT)
    assert a == load(ROOT / "rritemp-checks.json")
    print("RRI", {k: r["passes"] for k, r in a["criteria"].items()})
