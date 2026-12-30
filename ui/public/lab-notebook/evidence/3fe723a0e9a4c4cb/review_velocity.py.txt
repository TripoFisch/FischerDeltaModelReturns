"""Check aggregate records and reconstruct decisions with only standard Python."""

import json
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_turner_gauge_20261230"
DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
TARGETS = ("HOL", "OH4", "MAL", "RVB", "BDL")


def read(p):
    return json.loads(p.read_bytes())


def guard(rows):
    assert len(rows) == 7
    means = {k: mean(r[k] for r in rows) for k in rows[0]}
    results = {}
    for key, value in means.items():
        improvement = [r["hold"] - r[key] for r in rows]
        low = min((sum(improvement) - g) / 6 for g in improvement)
        wins = sum(g > 0 for g in improvement)
        results[key] = {
            "rmse": value,
            "wins": wins,
            "minimum_gain": low,
            "passes": wins >= 5 and low > 0 and value < means["hold"],
        }
    return results


def motion(velocity, section):
    prior = read(PRIOR / "clock.json")
    checks = []
    for d in DAYS:
        v = velocity[d]
        a = section[d]
        assert v["increment"] > 0
        for k, row in v["cases"].items():
            ref = prior[d]["periods"][k]["velocity"]
            assert row["n"] == ref["n"] and 0 <= row["wrong"] <= row["n"] and row["needed_90"] >= 0
            prev = row["wrong"]
            for name in ("half_tick", "centimetre", "three", "five"):
                q = row["stress"][name]
                assert 0 <= q["independent"] <= q["uniform"] <= row["wrong"] and q["independent"] <= prev
                prev = q["independent"]
            z = a["cases"][k]
            assert 0 < z["n"] <= row["n"]
            for u in z["scenarios"].values():
                assert u.get("min_area", 1) > 0 and u["wrong"] <= z["n"]
                assert z["limits"]["area"]["unavoidable"] <= u["wrong"]
            x, y = z["limits"]["area"], z["limits"]["joint"]
            assert 0 <= y["min_abs"] <= x["min_abs"] <= x["max_abs"] <= y["max_abs"]
            assert 0 <= y["unavoidable"] <= x["unavoidable"]
            if k == "all":
                assert z["n"] >= 0.75 * a["quarters"]
                for item in (x, y, *row["stress"].values()):
                    p = item["phase"]
                    assert p["minimum_minutes"] >= 0 and p["imaginary"][0] <= p["imaginary"][1]
                    assert p["cannot_match"] == (
                        p["imaginary"][0] > 1.0e-10 or p["imaginary"][1] < -1.0e-10 or p["real"][1] <= 0
                    )
        checks.append(
            {
                "date": d,
                "necessary": v["cases"]["all"]["necessary"],
                "joint_min": a["cases"]["all"]["limits"]["joint"]["phase"]["minimum_minutes"],
            }
        )
    return checks


def warming(temp, returning):
    early = []
    final = {}
    for r in temp.values():
        for p in r["periods"].values():
            for sub in p.values():
                for key in ("raw", "after_holland"):
                    a, b = sub["all"][key], sub["robust"][key]
                    assert 0 <= b["n"] <= a["n"]
                    for record in (a, b):
                        if record["n"]:
                            for response in record["response"].values():
                                assert sum(z["eligible"] for z in response.values()) <= record["n"]
                                for z in response.values():
                                    assert z["toward"] <= z["same_sign"] <= z["eligible"]
        h = r["periods"]["all"]["hour"]["all"]["raw"]
        assert h["n"] >= 48
        early.append(h["rms"])
    for group in ("all", "crossing"):
        values = []
        for rec in returning.values():
            a = rec[group]
            assert rec["volume"] > 0 and a["n"] >= 48
            assert rec["all"]["return"]["provided"] == rec["crossing"]["n"]
            for name, q in a.items():
                if name != "n":
                    assert 0 <= q["provided"] <= a["n"] and q["rmse"] >= 0.0
            values.append({k: r["rmse"] for k, r in a.items() if k != "n"})
        final[group] = guard(values)
    return {"early": guard(early), "returning": final}


def energy(tides):
    details = {}
    for d, r in tides.items():
        for site, row in r["sites"].items():
            if "squares" not in row:
                continue
            e = row["squares"]
            assert isclose(sum(e[k] for k in ("mean", "daily", "twice", "fast", "remaining")), e["total"])
            assert 0 <= e["unique_twice"] <= e["total"]
        site = r["sites"]["TRN"]
        e = site["squares"]
        info = details[d] = {
            "sequential": e["twice"] / e["total"],
            "unique": e["unique_twice"] / e["total"],
        }
        for mode in ("clock", "storage"):
            a = site["responses"][mode]
            for z in a.values():
                assert z["passes"] == (abs(z["gain_error"]) <= 0.2 and abs(z["phase_error"]) <= 20.0)
            info[mode] = sum(not v["passes"] for v in a.values())
        info["velocity_lag"] = site["meter"]["M2"]["delay"]
        info["flow_lag"] = site["modes"]["M2"]["delay"]
    return {
        "details": details,
        "reject": {k: sum(r[k] >= 2 for r in details.values()) >= 4 for k in ("clock", "storage")},
    }


def peers(rows):
    for r in rows.values():
        for v in r["stations"].values():
            assert ("scores" in v) == (v["n"] >= 48)
            for z in v.get("scores", {}).values():
                assert 0 <= z["available"] <= v["n"] and z["rmse"] >= 0
    all_sites = (*TARGETS, "TRN", "RRI")
    means = {}
    for s in all_sites:
        present = [r["stations"][s]["scores"] for r in rows.values() if "scores" in r["stations"][s]]
        means[s] = {
            "dates": len(present),
            "means": {k: mean(v[k]["rmse"] for v in present) for k in present[0]},
        }
    groups = {}
    for name, sites in (("transfer", TARGETS), ("original", ("TRN", "RRI"))):
        trials = []
        for row in rows.values():
            scores = [row["stations"][s]["scores"] for s in sites if "scores" in row["stations"][s]]
            trials.append({k: mean(x[k]["rmse"] for x in scores) for k in scores[0]})
        groups[name] = guard(trials)
    for key, r in groups["transfer"].items():
        ratios = [means[s]["means"][key] / means[s]["means"]["hold"] for s in TARGETS]
        r.update(better_sites=sum(v < 1 for v in ratios), worst_ratio=max(ratios))
        r["eligible"] = r["passes"] and r["better_sites"] >= 4 and r["worst_ratio"] <= 1.05
    return {"sites": means, **groups}


def long_study(p):
    old = read(p / "peers.json")
    data = read(p / "horizons.json")
    assert set(data) == set(DAYS)
    out = {}
    for h in ("1", "3", "6", "12", "24"):
        out[h] = {}
        for schedule in ("hourly", "separate"):
            table = []
            by = {s: [] for s in TARGETS}
            total = 0
            for d, r in data.items():
                assert r["issue"] == old[d]["issue"]
                live = []
                for s, entry in r["leads"][h].items():
                    v = entry[schedule]
                    if h == "1":
                        prev = old[d]["stations"][s]
                        assert prev["n"] == v["n"]
                        if "scores" in prev:
                            for k in ("hold", "fixed", "daily"):
                                assert prev["scores"][k] == v["scores"][k]
                    if "scores" not in v:
                        continue
                    total += v["n"]
                    item = {k: z["rmse"] for k, z in v["scores"].items()}
                    by[s].append(item)
                    live.append(item)
                table.append({k: mean(i[k] for i in live) for k in live[0]})
            q = guard(table)
            for key, z in q.items():
                ratios = [
                    mean(a[key] for a in group) / mean(a["hold"] for a in group) for group in by.values()
                ]
                z.update(better_sites=sum(v < 1 for v in ratios), worst_ratio=max(ratios))
                z["eligible"] = z["passes"] and z["better_sites"] >= 4 and z["worst_ratio"] <= 1.05
            out[h][schedule] = {"n": total, "scores": q}
    return out


def review(p):
    sets = {}
    old = read(PRIOR / "clock.json")
    for name in ("velocity", "section", "temperature", "returning", "tides", "peers"):
        r = sets[name] = read(p / (name + ".json"))
        assert set(r) == set(DAYS)
        for d, z in r.items():
            assert z["issue"] == old[d]["issue"]
            if name != "peers":
                assert z["water"] == old[d]["water"]
    return {
        "horizons": long_study(p),
        "motion": motion(sets["velocity"], sets["section"]),
        "thermal": warming(sets["temperature"], sets["returning"]),
        "tides": energy(sets["tides"]),
        "peers": peers(sets["peers"]),
    }


if __name__ == "__main__":
    assert __debug__ and review(HERE) == read(HERE / "summary.json")
    print("Checked seven Turner studies")
