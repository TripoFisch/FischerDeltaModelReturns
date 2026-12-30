"""Recompute controls, joins, weighted means and vetoes from public evidence."""

import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
WEST = ("MAL", "RVB", "BDL")
EAST = ("HOL", "OH4", "TRN")


def read(p):
    return json.loads(p.read_bytes())


def means(d, branch):
    for period, row in d[branch].items():
        weighted = {}
        n = 0
        for k, r in d["issues"].items():
            active = [v for v in r["metrics"][period].values() if branch != "common" or "hold" in v]
            if active:
                n += sum(v["base"]["n"] for v in active)
                weighted[k] = {a: mean(x[a]["rmse"] for x in active) for a in row["equal"]}
        assert weighted == row["starts"] and n == row["n"]
        assert {a: mean(x[a] for x in weighted.values()) for a in row["equal"]} == row["equal"]
    for key, group in (("west", WEST), ("inland", EAST), ("all", WEST + EAST)):
        v = d["regions"][key]
        for arm in v["mean"]:
            q = {
                k: mean(x[arm]["rmse"] for s, x in r["metrics"]["all"].items() if s in group)
                for k, r in d["issues"].items()
            }
            assert all(v["starts"][k][arm] == a for k, a in q.items()) and v["mean"][arm] == mean(q.values())
    for site, values in d["stations"].items():
        for mode, num in values.items():
            assert num == mean(
                v["metrics"]["all"][site][mode]["rmse"]
                for v in d["issues"].values()
                if site in v["metrics"]["all"]
            )


def gate(d, trial, ref, v):
    gains = {k: r[ref] - r[trial] for k, r in d["lead"]["all"]["starts"].items()}
    wins = sum(v > 0 for v in gains.values())
    assert v["wins"] == wins and v["gain"] == mean(gains.values())
    assert v["omissions"] == {k: mean(x for j, x in gains.items() if j != k) for k in gains}
    rv = d["issues"]["09-18"]["metrics"]["all"]["RVB"]
    assert v["september_rvb"] == rv[trial]["rmse"] / rv[ref]["rmse"]
    assert v["site"] == {s: x[trial] / x[ref] for s, x in d["stations"].items()}
    assert v["lead"] == {b: x["equal"][trial] / x["equal"][ref] for b, x in d["lead"].items()}
    safe = max(*v["site"].values(), *v["lead"].values(), v["september_rvb"]) <= 1.05
    assert v["passed"] == (
        safe and wins >= 5 and min(v["omissions"].values()) > 0 and mean(gains.values()) > 0
    )
    return safe


def main():
    old = read(HERE.parent / "delta_heat_influence_20261230" / "results.json")
    sky = read(HERE.parent / "delta_water_tags_20261230" / "paths.json")
    prior = read(HERE.parent / "delta_temp_cycles_20261230" / "agreement.json")
    r = read(HERE / "results.json")
    assert r["lead"]["all"]["n"] == 50954 and r["common"]["all"]["n"] == 50345
    assert tuple(r["issues"]) == DAYS
    means(r, "lead")
    means(r, "common")
    n = 0
    for day, rec in r["issues"].items():
        meta = rec["meta"]
        for key in ("issue", "cycle", "water", "driver_sha256", "supported_h"):
            assert meta[key] == sky["issues"][day]["meta"][key]
        c = meta["clocks"]
        t = c["utc"]
        assert (
            t["cycle"]
            == meta["cycle"]
            < max(t["latest_noaa"], t["latest_surface"])
            <= t["issue"]
            == meta["issue"]
        )
        assert set(meta["runs"]) == {"base", "C", "C0", "C1", "C2"}
        for mode, x in meta["runs"].items():
            assert x["budget"]["relative_error"] < 1e-7
            a = old["forecast"]["issues"][day]["meta"]["runs"][mode]
            assert all(x[k] == y for k, y in a.items() if k not in ("array", "control", "budget"))
            assert set(x["donors"]).isdisjoint(x["omit"])
        assert meta["runs"]["base"]["control"] == sky["issues"][day]["meta"]["ledger"]["L"]["digest"]
        assert set(c["by_site"]) == set(meta["runs"]["C"]["donors"])
        for v in c["by_site"].values():
            assert v["by_issue"] == v["by_restart"] == 0
            assert (
                v["first_retrieval"] > meta["issue"] and v["last_measurement"] <= meta["runs"]["C"]["restart"]
            )
            n += v["n"]
        for b, sites in rec["metrics"].items():
            for site, v in sites.items():
                for a in ("L", "C", "W", "base", "hold"):
                    origin = sky if a == "L" else old["forecast"]
                    assert v.get(a) == origin["issues"][day]["metrics"][b][site].get(a)
    print("Verified early donors", n)
    for m, c in r["checks"].items():
        gate(r, m, "L", c["weather"])
        safe = gate(r, m, "base", c["original"])
        both = all(r["regions"][k]["mean"][m] < r["regions"][k]["mean"]["L"] for k in ("west", "inland"))
        assert c["both"] == both
        assert c["sites"] == sum(a < 1 for a in c["weather"]["site"].values())
        assert c["passed"] == (safe and c["weather"]["passed"] and both and c["sites"] >= 4)
    assert r["passed"] == (
        old["summary"]["joint_followup"] and all(v["passed"] for v in r["checks"].values())
    )
    for name in ("contrast", "shares"):
        d = read(HERE / (name + ".json"))
        assert d["lead"]["all"]["n"] == 50345 and tuple(d["issues"]) == DAYS
        means(d, "lead")
        for day, case in d["issues"].items():
            orig = r["issues"][day]
            assert case["meta"]["raw"] == orig["meta"]["runs"]["C"]["array"]
            for s, x in case["meta"]["history"].items():
                assert x["by_issue"] == 0 and (x["last"] is None or x["last"] <= case["meta"]["issue"])
            for b, sites in case["metrics"].items():
                for s, v in sites.items():
                    ref = orig["metrics"][b][s]
                    assert v["base"] == ref["CL"] and v["hold"] == ref["hold"]
                    if b == "all":
                        assert v["discount"] == prior["records"][day]["all"][s]["discount"]
        for m, v in d["checks"].items():
            for a in ("base", "hold"):
                gate(d, m, a, v[a])
            y = [u["discount"] - u[m] for u in d["regions"]["all"]["starts"].values()]
            assert v["discount_wins"] == sum(x > 0 for x in y)
            assert v["discount_lowest_omission_gain"] == min(sum(y) - x for x in y) / (len(y) - 1)
            ok = (
                v["discount_wins"] >= 5
                and v["discount_lowest_omission_gain"] > 0
                and v["base"]["passed"]
                and v["hold"]["passed"]
            )
            if name == "shares":
                gate(d, m, "moving", v["moving"])
                ok = ok and v["moving"]["wins"] >= 5 and min(v["moving"]["omissions"].values()) > 0
            assert v["passed"] == ok
        for m, s in d["error_breakdown"].items():
            a = [v[m] for rows in d["issues"].values() for v in rows["metrics"]["all"].values()]
            assert s["mse"] == mean(y["rmse"] ** 2 for y in a)
            assert s["bias_squared"] == mean(y["bias"] ** 2 for y in a)
            assert s["share"] == s["bias_squared"] / s["mse"]
        print(name, d["regions"]["all"]["mean"])


if __name__ == "__main__":
    main()
