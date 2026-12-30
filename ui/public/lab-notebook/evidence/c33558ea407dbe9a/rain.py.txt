"""Diagnostic upper and lower timing limits for measured farm drainage."""

import csv
import json
import math
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from inventory import HERE, digest, keep
from meters import DAY, read, regular
from rain_source import fetch

AREA = 3636 * 43560 * 0.3048**2


def gauge(f):
    obs = {}
    dates = set()
    reasons = Counter()
    for row in csv.DictReader(f.read_text().splitlines()):
        t = date.fromisoformat(row["DATE"])
        assert date(1994, 8, 8) <= t <= date(1995, 12, 19) and t not in dates
        dates.add(t)
        flags = row["PRCP_ATTRIBUTES"].split(",")
        if not row["PRCP"] or len(flags) < 3:
            reasons["missing"] += 1
            continue
        if flags[1] or flags[0] not in ("", "T"):
            reasons["quality_or_measurement_" + flags[0]] += 1
            continue
        v = float(row["PRCP"])
        if not math.isfinite(v) or v < 0:
            reasons["invalid"] += 1
            continue
        if flags[0] == "T":
            assert v == 0
        obs[t] = v
    return obs, {
        "usable": len(obs),
        "absent_dates": 499 - len(dates),
        "rejected": reasons,
    }


def equivalent(w, obs, shift):
    amounts = [obs.get(w.start + timedelta(days=i + shift)) for i in range(w.days)]
    if None in amounts:
        return None
    return sum(amounts) * 0.001 * AREA / (DAY * w.days)


def changes(prior, target, obs, shift, oracle):
    # All target volumes are withheld from the predictor. The oracle uses
    # target WEATHER explicitly and is kept separate from past-day tests.
    assert len(prior) == 4 and prior[-1].finish == target.start
    assert oracle or shift <= 0
    pair = [prior[-1], target] if oracle else prior[-2:]
    p, q = [equivalent(w, obs, shift) for w in pair]
    if p is None or q is None:
        return None
    base = prior[-1].total / (prior[-1].days * DAY)
    return {
        "last": base,
        "half": max(0.0, base + 0.5 * (q - p)),
        "full": max(0.0, base + q - p),
    }


def compare(pairs, obs, shift, oracle):
    included = []
    for history, target in pairs:
        pred = changes(history, target, obs, shift, oracle)
        if pred is None:
            continue
        truth = target.total / (target.days * DAY)
        included.append((target, {k: v - truth for k, v in pred.items()}))
    out = {"eligible": len(included), "excluded": len(pairs) - len(included)}
    for name, rows in [
        ("all", included),
        ("winter", [r for r in included if r[0].finish.month in (11, 12, 1, 2, 3)]),
        ("warm", [r for r in included if r[0].finish.month not in (11, 12, 1, 2, 3)]),
    ]:
        if not rows:
            continue
        days = sum(w.days for w, _ in rows)
        scores = {}
        for k in ("last", "half", "full"):
            scores[k] = {
                "mae_m3_s": sum(w.days * abs(z[k]) for w, z in rows) / days,
                "bias_m3_s": sum(w.days * z[k] for w, z in rows) / days,
                "clipped_zero": sum(
                    abs(z[k] + w.total / (w.days * DAY)) < 1e-12 for w, z in rows
                ),
                "closer": sum(abs(z[k]) + 1e-12 < abs(z["last"]) for w, z in rows),
                "worse": sum(abs(z[k]) > abs(z["last"]) + 1e-12 for w, z in rows),
            }
        out[name] = {"intervals": len(rows), "days": days, "rules": scores}
    return out


def test(segments, obs):
    pairs = [(p[i - 4 : i], p[i]) for p in segments for i in range(4, len(p))]
    return {
        label: {str(k): compare(pairs, obs, k, oracle) for k in shifts}
        for label, oracle, shifts in [
            ("earlier", False, (-1, 0)),
            ("hindsight", True, (-1, 0, 1)),
        ]
    }


def run(history, folder):
    src = fetch(folder)
    expected = json.loads(
        (HERE.parent / "new_hope_history_20261230" / "rates.json").read_bytes()
    )
    assert (
        digest(history / "twitchell.html") == expected["sources"]["twitchell"]["sha256"]
    )
    assert b"3,636" in (history / "twitchell.html").read_bytes()
    segments, _receipt = read(history)
    results = {}
    for code in src["stations"]:
        obs, quality = gauge(folder / (code + ".csv"))
        results[code] = {
            "quality": quality,
            "all": test(segments, obs),
            "regular": test(regular(segments), obs),
        }
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    out = run(*map(Path, sys.argv[1:]))
    for code, checks in out.items():
        print(code, checks["quality"])
        for case in ["all", "regular"]:
            for t, req in checks[case].items():
                for shift, row in req.items():
                    if not row["eligible"]:
                        continue
                    r = row["all"]
                    print(
                        case,
                        t,
                        shift,
                        r["intervals"],
                        r["days"],
                        {k: round(s["mae_m3_s"], 4) for k, s in r["rules"].items()},
                    )
    keep("rain.json", out)
