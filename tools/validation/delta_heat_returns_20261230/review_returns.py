"""Rebuild all published summaries from the aggregate records (standard library)."""

import json
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
BRANCHES = ROOT.parent / "delta_heat_branches_20261230"
SITES = ("OH4", "TRN", "HOL")
ALL = ("MAL", "RVB", "BDL", "HOL", "OH4", "TRN")
DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")


def read(p):
    return json.loads(p.read_bytes())


def close(x, y, tol=1.0e-8):
    assert isclose(x, y, rel_tol=tol, abs_tol=1.0e-10), (x, y)


def identity(cases, earlier):
    assert set(cases) == set(DAYS) == set(earlier)
    for day, r in cases.items():
        for k in ("issue", "water", "hours"):
            assert r[k] == earlier[day][k]


def sensors(base):
    rows = read(base / "ports.json")
    d = rows["cases"]
    dr = read(BRANCHES / "delivery.json")["drainage"]
    identity(d, dr)
    for day, r in d.items():
        assert not any(
            r[k] for k in ("linked", "identifier", "possible", "matched_m3", "outlet_thermometers")
        )
        assert r["ports"] == dr[day]["ports"] and 0 < r["active"] <= r["ports"]
        close(r["volume"], dr[day]["volume_m3"])
    return {
        "series": sum(rows["inventory"].values()),
        "ports": max(r["ports"] for r in d.values()),
        "active": sorted({r["active"] for r in d.values()}),
        "received_m3": sum(r["volume"] for r in d.values()),
        "outlet_m3": sum(r["matched_m3"] for r in d.values()),
    }


def score(rows):
    a = [r["flow"]["all"] for r in rows]
    paired = [x for x in a if x["hold"] is not None]
    return {
        "matches": sum(x["n"] for x in a),
        "dates": len(a),
        "rmse": mean(x["rmse"] for x in a),
        "direction": mean(x["direction"] for x in a),
        "bias": mean(x["bias"] for x in a),
        "paired": len(paired),
        "wins": sum(x["rmse"] < x["hold"] for x in paired),
        "paired_rmse": mean(x["rmse"] for x in paired) if paired else None,
        "paired_hold": mean(x["hold"] for x in paired) if paired else None,
    }


def flow(base):
    rows = read(base / "discharge.json")
    dr = read(BRANCHES / "delivery.json")["sjr"]
    identity(rows, dr)
    for d, z in rows.items():
        r = z["Vernalis"]
        close(r["volume_m3"], dr[d]["volume_m3"])
        assert r["flow"]["all"]["n"] == z["support"]["n"] == z["support"]["late"]
        for s, rec in z["sites"].items():
            assert rec["split"] == (dr[d]["stations"][s]["first"] if d == "10-18" and s != "HOL" else 192.0)
            for k in ("water_temperature", "specific_conductance"):
                m = rec[k]
                ok = min(m["earlier_n"], m["later_n"]) >= 48
                assert ok == ("difference" in m)
                if ok:
                    close(m["later"] - m["earlier"], m["difference"])
        for rec in [r, *z["sites"].values()]:
            f = rec["flow"]
            assert f["all"]["n"] == f["week1"]["n"] + f["week2"]["n"]
            assert f["all"]["slots"] == int(4 * z["hours"])
            for k, u in f.items():
                assert u["n"] <= u["slots"]
                if u["n"] < 48:
                    assert "rmse" not in u
                    continue
                close(u["bias"], u["sim"] - u["obs"])
                assert abs(u["bias"]) <= u["rmse"] + 1.0e-10 and 0 <= u["direction"] <= 1
                assert (u["hold"] is None) == (rec["hold"] is None)
    local = {s: score([v["sites"][s] for v in rows.values()]) for s in SITES}
    v = max(rows, key=lambda d: rows[d]["Vernalis"]["volume_m3"])
    k = max(rows, key=lambda d: rows[d]["Vernalis"]["flow"]["all"]["obs"])
    return {
        "inflow": score([v["Vernalis"] for v in rows.values()]),
        "local": local,
        "highest_source": k,
        "largest_volume": v,
    }


def cohorts(base):
    rows = read(base / "cohorts.json")
    dr = read(BRANCHES / "delivery.json")["sjr"]
    identity(rows, dr)
    q = read(base / "discharge.json")
    residual = []
    support = []
    peak = {}
    for d, r in rows.items():
        runs = r["runs"]
        assert r["source"] == q[d]["support"]
        close(runs["base"]["mass"], dr[d]["volume_m3"])
        assert runs["early"]["mass"] <= runs["base"]["mass"]
        support.append(runs["base"]["support"])
        for run in runs.values():
            led = run["ledger"]
            assert led["mass_start"] == 0 and run["support"] == support[-1] and 0 <= run["support"] <= 1
            close(led["in"], run["mass"], 1.0e-6)
            residual.append(abs(led["unaccounted"]) / run["mass"])
        peak[d] = {}
        for s, site in r["sites"].items():
            prior = dr[d]["stations"][s]
            for k, v in prior.items():
                assert v == site["base"][k]
            assert site["base"]["peak"] == site["base"]["at_peak"]
            for rec in site.values():
                assert 0 <= rec["at_peak"] <= rec["peak"] and 0 <= rec["above_h"] <= r["hours"]
                assert (rec["above_h"] > 0) == (rec["first"] is not None)
            if prior["peak"] > 0.01:
                peak[d][s] = {
                    "early_fraction": site["early"]["at_peak"] / prior["peak"],
                    "adjusted_difference": site["adjusted"]["at_peak"] - prior["peak"],
                }
    assert max(residual) < 1.0e-7
    return {
        "maximum_relative_residual": max(residual),
        "minimum_support": min(support),
        "peaks_above_one_percent": peak,
    }


def sensitivity(base):
    d = read(base / "bounds.json")
    old = read(BRANCHES / "rivers.json")
    prior = read(BRANCHES / "levels.json")["issues"]
    assert set(d) == set(DAYS)
    results = []
    bydate = {}
    labels = ("original", "cool", "warm", "optimistic", "cool_mean", "warm_mean")
    for day, case in d.items():
        for k in ("issue", "water", "driver_sha256", "cycle", "supported_h"):
            assert case[k] == old[day][k]
        assert case["cycle"] < case["issue"]
        for mode in ("cool", "warm"):
            r = case["ledgers"][mode]
            assert r["budget"]["relative_error"] < 1.0e-7 and len(r["hash"]) == 64
            for k in ("issue", "water", "driver_sha256", "cycle"):
                assert r["source"][k] == case[k]
            q = r["source"]
            store = prior[day]["meta"]["ledgers"]["store"]["source"]["storage"]
            close(q["volume"], store["volume_m3"])
            assert q["ports"] == store["ports"] and (1 if mode == "warm" else -1) * q["energy"] > 0
        assert case["sites"].keys() == old[day]["sites"].keys()
        for s, r in case["sites"].items():
            ref = old[day]["sites"][s]
            close(r["original"], ref["base"]["original"])
            assert 0 <= r["inside"] <= r["n"] == ref["n"]
            assert 0 <= r["optimistic"] <= min(r["cool"], r["warm"], r["original"]) + 1.0e-12
            results.append((s, r))
        bydate[day] = {k: mean(r[k] for r in case["sites"].values()) for k in labels}
    assert sum(r["n"] for s, r in results) == 50345

    def compact(group):
        return {
            **{k: mean(r[k] for r in group) for k in labels},
            **{k: sum(r[k] for r in group) for k in ("n", "inside", "opposite")},
        }

    whole = compact([r for s, r in results])
    whole.update({k: mean(r[k] for r in bydate.values()) for k in labels})
    return {
        "all": whole,
        "starts": bydate,
        "sites": {s: compact([r for j, r in results if j == s]) for s in ALL},
    }


def signs(base):
    r = read(base / "direction.json")
    stats = read(base / "discharge.json")
    earlier = read(base / "cohorts.json")
    assert set(r) == set(DAYS)
    supported = []
    for day, stations in r.items():
        assert set(stations) == {"OH4", "TRN"}
        for s, rows in stations.items():
            passing = rows["pulse"]
            assert passing["quarters"] == earlier[day]["sites"][s]["base"]["above_h"] * 4
            for k in ("matches", "quarters"):
                assert passing[k] == rows["rising"][k] + rows["falling_or_steady"][k]
            assert (
                passing["matches"] + rows["other"]["matches"] == stats[day]["sites"][s]["flow"]["all"]["n"]
            )
            for row in rows.values():
                n = row["matches"]
                assert 0 <= n <= row["quarters"]
                if n == 0:
                    assert not row["passes"]
                    continue
                assert 0 <= row["opposed"] <= row["moving"] <= n and row["opposed"] <= row["wrong"] <= n
                if "wrong_weight" in row:
                    assert 0 <= row["wrong_weight"] <= 1.0
                assert row["passes"] == (
                    n >= 48
                    and n >= 0.75 * row["quarters"]
                    and row["wrong"] <= 0.1 * n
                    and 0.8 <= row["gross_ratio"] <= 1.2
                )
            if passing["passes"]:
                supported.append([day, s])
    return supported


def review(base):
    return {f.__name__: f(base) for f in (sensors, flow, cohorts, signs, sensitivity)}


if __name__ == "__main__":
    assert __debug__ and review(ROOT) == read(ROOT / "summary.json")
    print("Verified all five return-water studies")
