"""Rebuild matched thermal results from site-start summaries alone."""

import json
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def check_capture(folder, study):
    rec = load(folder / (study + ".json"))
    assert rec["archive"] == load(ROOT / "pondsites.json")["archive"]
    prior = load(ROOT / "pondflux-levels.json")["issues"]
    assert rec["issues"].keys() == prior.keys()
    for day, row in rec["issues"].items():
        m = prior[day]["meta"]
        proof = row["certified"]
        assert m["restored"]["array"] == proof["control"]["original"]
        assert m["ledgers"]["pondflux"]["hash"] == proof["pondflux"]["original"]
        assert all(len(x["extended"]) == 64 for x in proof.values())
    return rec


def grouped(rows, quantity="rmse"):
    return {k: fmean(v[quantity][k] for v in rows) for k in rows[0][quantity]}


def mean(rows):
    return {k: fmean(v[k] for v in rows) for k in rows[0]} if rows else {}


def tally(rows):
    if not rows:
        return None
    dates = sorted({d for d, s in rows})
    sites = sorted({s for d, s in rows})
    by_site = {s: grouped([v for (q, n), v in rows.items() if n == s]) for s in sites}
    by_day = {d: grouped([v for (q, n), v in rows.items() if q == d]) for d in dates}
    general = mean(list(by_day.values()))
    omit_day = {k: mean([v for d, v in by_day.items() if d != k]) for k in dates}
    omit_site = {}
    for s in sites:
        alone = []
        for d in dates:
            subset = [v for (q, n), v in rows.items() if q == d and n != s]
            if subset:
                alone.append(grouped(subset))
        omit_site[s] = mean(alone)
    return {
        "n": sum(v["n"] for v in rows.values()),
        "pairs": len(rows),
        "equal": general,
        "bias": mean(
            [
                grouped([v for (q, n), v in rows.items() if q == d], "bias")
                for d in dates
            ]
        ),
        "site": by_site,
        "start": by_day,
        "omit_start": omit_day,
        "omit_site": omit_site,
    }


def better(a):
    return bool(a and a["pondflux"] < min(a["control"], a["hold"]))


def inspect(folder):
    full = check_capture(folder, "pondchannels")
    meta = full["details"]
    chosen = set()
    for s, row in meta.items():
        gap = row["gap_m"]
        use = (
            not row["original"]
            and bool(row["channel"])
            and 0 <= row["position_m"] <= row["length_m"]
            and gap is not None
            and gap <= 500.0
        )
        assert use == row["eligible"]
        if use:
            chosen.add(s)
    records = {}
    for day, rec in full["issues"].items():
        assert rec["stations"].keys() == {
            s for s, r in meta.items() if not r["original"]
        }
        for s, data in rec["stations"].items():
            supported = (
                data["lag_s"] is not None
                and data["lag_s"] <= 14400
                and data["n"] >= 168
                and data["days"] >= 7
            )
            assert ("bands" in data) == supported
            if not supported:
                continue
            band = data["bands"]
            assert (
                data["n"]
                == band["all"]["n"]
                == sum(
                    band[k]["n"]
                    for k in ("day_one", "days_2_7", "days_8_14")
                    if band[k]
                )
            )
            assert data["n"] <= data["after"]["kept"] and data["lag_s"] >= 0
            records[(day, s)] = band

    def test(allowed):
        result = {}
        for k in ("all", "hour_one", "day_one", "days_2_7", "days_8_14"):
            result[k] = tally(
                {(d, s): q[k] for (d, s), q in records.items() if s in allowed and q[k]}
            )
        a = result["all"]
        if not a:
            return {"passes": False, "sites": []}
        week = result["days_8_14"]
        broad = [s for s in allowed if sum(1 for d, n in records if n == s) >= 5]
        checks = {
            "mean": better(a["equal"]),
            "five": sum(better(v) for v in a["start"].values()) >= 5,
            "majority": sum(better(v) for v in a["site"].values()) * 2 > len(a["site"]),
            "omissions": all(better(v) for v in a["omit_start"].values()),
            "sites": len(broad) >= 3,
            "week": bool(
                week and week["equal"]["pondflux"] <= week["equal"]["control"]
            ),
        }
        return {
            "passes": all(checks.values()),
            "checks": checks,
            "broad": sorted(broad),
            "results": result,
        }

    return {"primary": test(chosen), "unfiltered": test(set(meta))}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    r = inspect(ROOT)
    assert r == load(ROOT / "pondchannels-checks.json")
    print("Additional CDEC channels", {k: x["passes"] for k, x in r.items()})
