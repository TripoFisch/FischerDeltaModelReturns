"""Grade the four-station supplement after its last target and all controls mature."""

import argparse
import json
import time
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import score_lasting
import score_outlook
from fdmr_runner import contest
from lock_flood import (
    EXTRA,
    HERE,
    NOON,
    ORIGIN,
    PREVIOUS,
    PUB,
    STATIONS,
    STOP,
    need,
    sha,
)

MATURE = ((STOP + 43199) // 43200) * 43200


def verify(a, b, c, cutoff, now):
    need(cutoff >= MATURE, "incomplete window")
    prior = score_lasting.verify(a, b, now, cutoff)
    origin = {r["site"]: r for r in prior if r["site"] in STATIONS}
    rec = json.loads((HERE / "flood.json").read_bytes())
    need(
        sha(b) == rec["previous"] == PREVIOUS and sha(c) == rec["forecast"],
        "invalid digest",
    )
    need(PUB < rec["locked"] < NOON, "out of window")
    for name in ("lock_flood.py", "score_flood.py", "plan.md"):
        need(sha(HERE / name) == rec["sources"][name], "changed method")
    doc = json.loads(c.read_bytes())
    need(
        {r["site"] for r in doc["rows"]} == set(origin) == set(STATIONS)
        and len(doc["rows"]) == 4,
        "lost site",
    )
    for k, v in {
        "issue": ORIGIN,
        "published": PUB,
        "through": STOP,
        "after": NOON,
    }.items():
        need(doc[k] == rec[k] == v, "wrong clock")
    for row in doc["rows"]:
        old = origin[row["site"]]
        need(all(row[k] == old[k] for k in old if k != "forecasts"), "location changed")
        f = row["forecasts"]
        need(set(f) == set(old["forecasts"]) | set(EXTRA), "method missing")
        need(all(f[k] == v for k, v in old["forecasts"].items()), "control changed")
        for name in ("memory", "steady"):
            need(
                f["envelope_" + name] == f[name if rec["within"] else "lasting"],
                "choice changed",
            )
    return doc["rows"], rec["within"]


def qualify(coverage, pooled, gauges, active):
    q = "specific_conductance"
    stations = {"cdec/" + s for s in STATIONS}
    complete = {
        r["gauge"]
        for r in coverage
        if r["quantity"] == q and set(range(2, 15)) <= set(r["days"])
    }
    checks = {"all_days": complete == stations, "changed_regime": active}
    for w in ("d14", "later"):
        candidate = q, w, "envelope_steady"
        sites = gauges.get(candidate, {})
        ok = set(sites) == stations
        for method in ("DSM2", "issued", "hold", "lasting"):
            peer = q, w, method
            checks[w + "_" + method] = (
                ok
                and set(gauges.get(peer, {})) == stations
                and all(pooled[candidate][k] < pooled[peer][k] for k in ("rmse", "mae"))
            )
        control = gauges.get((q, w, "lasting"), {})
        for s in stations:
            incumbent = control.get(s, {}).get("rmse")
            v = sites.get(s, {}).get("rmse")
            checks[w + "_" + s] = (
                v is not None
                and incumbent is not None
                and (
                    v < incumbent
                    if s in ("cdec/SDC", "cdec/GSS")
                    else v <= 1.10 * incumbent
                )
            )
    checks["qualifies"] = all(checks.values())
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "supplement", "forecast", "observations", "result"):
        p.add_argument(arg, type=Path)
    p.add_argument("--through", required=True)
    a = p.parse_args()
    cutoff = int(
        datetime.strptime(a.through, "%Y-%m-%dT%H:00:00Z")
        .replace(tzinfo=UTC)
        .timestamp()
    )
    rows, active = verify(
        a.original, a.supplement, a.forecast, cutoff, int(time.time())
    )
    before = sha(a.observations)
    with closing(contest._read_only(a.observations)) as db:
        errors, coverage = score_outlook.evaluate(
            rows, contest._Observations(db), cutoff
        )
    need(sha(a.observations) == before, "changed observation archive")
    stations, summary, pooled, gauges = score_outlook.calculate(errors)
    result = {
        "through": cutoff,
        "observationDigest": before,
        "checks": qualify(coverage, pooled, gauges, active),
        "coverage": coverage,
        "stations": stations,
        "summary": summary,
    }
    with a.result.open("x") as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main()
