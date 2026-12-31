"""Compare the locked supplement with exactly the previous targets and controls."""

import argparse
import json
import time
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import score_outlook
from fdmr_runner import contest
from lock_lasting import HERE, NOON, ORIGIN, PRIOR, PUB, STOP, need, sha


def verify(a, b, now, cutoff):
    original = score_outlook.check(a, cutoff, now)
    rec = json.loads((HERE / "supplement.json").read_bytes())
    need(
        sha(b) == rec["forecast"] and rec["previous"] == PRIOR and sha(a) == PRIOR,
        "invalid forecast digest",
    )
    need(PUB < rec["locked"] < NOON < cutoff, "invalid seal")
    for name in ("score_lasting.py", "lock_lasting.py", "plan.md"):
        need(rec["sources"][name] == sha(HERE / name), "study changed")
    obj = json.loads(b.read_bytes())
    for k, val in {
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
    }.items():
        need(rec[k] == obj[k] == val, "unexpected clock")
    for old, new in zip(original, obj["rows"], strict=True):
        need(
            all(new[k] == old[k] for k in old if k != "forecasts"), "different targets"
        )
        controls = old["forecasts"]
        proposals = new["forecasts"]
        need(all(controls[m] == proposals[m] for m in controls), "different control")
        need(
            set(proposals) - set(controls) == {"joint", "lasting"},
            "unexpected proposal",
        )
        if new["param"] == "salinity":
            need(
                proposals["lasting"] == proposals["joint"] == controls["combined"],
                "salinity changed",
            )
    return obj["rows"]


def tests(cutoff, coverage, network, by_site):
    q = "specific_conductance"
    active = [r for r in coverage if r["quantity"] == q]
    sites = {r["gauge"] for r in active}
    checks = {
        "mature": cutoff >= STOP,
        "allStarts": len(sites) == 23,
        "complete": bool(active)
        and all(set(range(2, 15)) <= set(r["days"]) for r in active),
    }
    for window in ("later", "d14", "exact"):
        key = q, window, "lasting"
        values = by_site.get(key, {})
        adequate = bool(sites) and set(values) == sites
        checks[window + "_all"] = adequate
        for peer in ("joint", "combined", "issued", "DSM2", "hold"):
            if window == "exact" and peer not in ("joint", "combined"):
                continue
            ref = q, window, peer
            comparable = adequate and set(by_site.get(ref, {})) == sites
            if window == "exact" or peer == "joint":
                result = comparable and network[key]["rmse"] <= network[ref]["rmse"]
            else:
                result = comparable and all(
                    network[key][m] < network[ref][m] for m in ("rmse", "mae")
                )
            checks[window + "_" + peer] = result
        if window != "exact":
            checks[window + "_majority"] = (
                adequate
                and sum(
                    v["rmse"] < by_site[q, window, "DSM2"][s]["rmse"]
                    for s, v in values.items()
                )
                > len(sites) / 2
            )
            checks[window + "_guard"] = adequate and all(
                v["rmse"] <= 1.1 * by_site[q, window, "issued"][s]["rmse"]
                for s, v in values.items()
            )
    checks["qualifies"] = all(checks.values())
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "supplement", "observations", "result"):
        p.add_argument(arg, type=Path)
    p.add_argument("--through", required=True)
    a = p.parse_args()
    end = int(
        datetime.strptime(a.through, "%Y-%m-%dT%H:00:00Z")
        .replace(tzinfo=UTC)
        .timestamp()
    )
    rows = verify(a.original, a.supplement, int(time.time()), end)
    with closing(contest._read_only(a.observations)) as db:
        errors, coverage = score_outlook.evaluate(rows, contest._Observations(db), end)
    station, summary, pooled, gauges = score_outlook.calculate(errors)
    report = {
        "cutoff": end,
        "coverage": coverage,
        "observationSnapshot": sha(a.observations),
        "conductivityChecks": tests(end, coverage, pooled, gauges),
        "stations": station,
        "summary": summary,
    }
    with a.result.open("x", encoding="utf8") as f:
        json.dump(report, f, allow_nan=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
