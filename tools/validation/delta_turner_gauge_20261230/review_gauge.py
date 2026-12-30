"""Offline checks of the published support and comparisons without gauge archives."""

import json
from math import isclose
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "delta_heat_returns_20261230"
PRIOR = HERE.parent / "delta_heat_branches_20261230"
DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
SPECIAL = "10-18"


def read(path):
    return json.loads(path.read_bytes())


def light(base, file, prior):
    rows = read(base / (file + ".json"))
    assert set(rows) == set(DAYS) == set(prior)
    for d, row in rows.items():
        for k in ("issue", "water"):
            assert row[k] == prior[d][k]
    return rows


def count(d):
    assert (
        0 <= d["wrong"] <= d["n"]
        and 0 <= d["opposed"] <= min(d["moving"], d["wrong"])
        and d["moving"] <= d["n"]
    )


def clock(base, prior):
    rows = light(base, "clock", prior)
    before = read(PREV / "direction.json")
    vels = []
    differences = 0
    for d, r in rows.items():
        assert r["n"] == prior[d]["hours"] * 4
        for m in r["sensors"].values():
            assert m["missing"] + m["valid"] == r["n"]
            assert (
                m["valid"] + sum(m.get(k, 0) for k in ("flagged", "off_grid_or_unit", "invalid"))
                == m["rows"]
            )
            differences += m.get("clock_conflict", 0) + m.get("no_obsDate", 0)
        for k, p in r["periods"].items():
            q = p["original"]
            count(q)
            assert p["runs"]["total"] == q["wrong"] and q["n"] <= p["slots"]
            prev = before[d]["TRN"]
            if k == "all":
                for x, y in (("n", "matches"), ("wrong", "wrong")):
                    assert q[x] == sum(prev[m].get(y, 0) for m in ("pulse", "other"))
                vels.append(p["velocity"])
            else:
                key = "falling_or_steady" if k == "retreat" else k
                assert q["n"] == prev[key]["matches"] and q["wrong"] == prev[key]["wrong"]
            v = p["velocity"]
            assert (
                0 <= v["consistent"] <= v["active"] <= v["n"] <= q["n"]
                and 0 <= v["corroborates"] <= v["conflict"] <= q["wrong"]
            )
            for a in p["common"].values():
                count(a)
                assert a["n"] == p["common"]["nominal"]["n"] <= q["n"]
    metrics = {
        k: sum(v[k] for v in vels)
        for k in ("consistent", "active", "n", "velocity_differs", "corroborates", "conflict")
    }
    metrics.update(
        label_disagreements=differences,
        stored=sum(r["other_archive"]["matches"] for r in rows.values()),
        matched=sum(r["other_archive"]["within_001"] for r in rows.values()),
    )
    trial = rows[SPECIAL]["periods"]["rising"]["common"]
    metrics["rise_wrong"] = {k: z["wrong"] for k, z in trial.items()}
    metrics["rise_common"] = trial["nominal"]["n"]
    return metrics


def stages(base, prior):
    rows = light(base, "neighbours", prior)
    reference = read(base / "clock.json")
    for d, r in rows.items():
        for k, p in r["periods"].items():
            original = reference[d]["periods"][k]["original"]
            assert p["reference_slots"] == original["n"]
            for u, v in original.items():
                assert p["sites"]["TRN"]["flow"][u] == v
            for z in p["sites"].values():
                for a in z.values():
                    assert a["n"] <= p["reference_slots"]
                    assert a["supported"] == (a["n"] >= 48 and a["n"] >= 0.75 * p["reference_slots"])
                    if "rmse" in a:
                        assert a["rmse"] + 1.0e-12 >= abs(a["bias"])
    rise = rows[SPECIAL]["periods"]["rising"]
    return {
        "rising": {
            s: y["flow"]["wrong"] / y["flow"]["n"]
            for s, y in rise["sites"].items()
            if y["flow"]["supported"]
        },
        "rri_change_ratios": {
            d: p["periods"]["all"]["trn_rri"]["change"]["modeled"]
            / p["periods"]["all"]["trn_rri"]["change"]["measured"]
            for d, p in rows.items()
            if p["periods"]["all"]["trn_rri"]["change"]["supported"]
        },
    }


def thermal(base, prior):
    rows = light(base, "thermal", prior)
    previous = read(PRIOR / "rivers.json")
    fractions = {}
    for d, r in rows.items():
        for s, z in r["sites"].items():
            if z is None:
                assert s not in previous[d]["sites"]
                continue
            orig = previous[d]["sites"][s]
            raw = z["all_temperature"]
            assert orig["n"] == raw["n"] and isclose(orig["base"]["original"], raw["rms"], abs_tol=1.0e-10)
            b = z["balance"]
            assert b["n"] + b["removed"] == raw["n"] and isclose(
                b["means"] + b["residual"], b["all"], abs_tol=1.0e-10
            )
            assert b["blocks"] * 75 <= b["n"] <= b["blocks"] * 100
            if s == "TRN":
                fractions[d] = b["means"] / b["all"]
            for p in z["periods"].values():
                for k, a in p["scores"].items():
                    assert a["n"] == sum(p[n][k]["n"] for n in ("agree", "conflict")) <= p["flow_slots"]
                    if a["n"]:
                        assert isclose(
                            a["rms"] ** 2 * a["n"],
                            sum(p[n][k]["n"] * p[n][k].get("rms", 0) ** 2 for n in ("agree", "conflict")),
                            abs_tol=1.0e-10,
                        )
                for c in p["blocks"]:
                    assert min(c[k]["n"] for k in ("agree", "conflict")) >= 8
    blk = rows[SPECIAL]["sites"]["TRN"]["periods"]["rising"]["blocks"]
    return {
        "mean_term": fractions,
        "common_blocks": len(blk),
        "higher_on_conflict": sum(c["conflict"]["rms"] > c["agree"]["rms"] for c in blk),
    }


def circular(x):
    return (x + 745 / 2) % 745 - 745 / 2


def phase(base, prior):
    rows = light(base, "offset", prior)
    stats = {}
    for d, r in rows.items():
        for a in r["station"].values():
            for label in ("model", "field"):
                if label not in a:
                    continue
                z = a[label]
                assert a["n"] >= 0.75 * prior[d]["hours"] * 4 and z["magnitude"] > 0.0
                assert isclose(circular(z["minutes"] - r["panel"][label]), z["relative"], abs_tol=1.0e-9)
        assert ("stress" in r) == (d < "11-02")
    for name in rows[SPECIAL]["station"]:
        info = {}
        for label in ("field", "model"):
            if not all(label in r["station"][name] for r in rows.values()):
                continue
            z = [rows[d]["station"][name][label]["relative"] for d in DAYS]
            a, b = median(z[:5]), median(z[5:])
            info[label] = {"earlier": a, "later": b, "change": circular(b - a)}
        stats[name] = info
    return stats


def rating(base, prior):
    rows = read(base / "rating.json")
    assert set(rows) == set(DAYS)
    signs = {}
    original = []
    alternate = []
    for d, r in rows.items():
        assert r["train"] == [t for t in DAYS[-2:] if t != d]
        a = r["scores"]["all"]
        assert r["quarters"] == prior[d]["hours"] * 4 and r["fit"]["n"] > 0
        assert a["n"] >= r["scores"]["positive"]["n"] + r["scores"]["negative"]["n"]
        ok = a["n"] >= 0.75 * r["quarters"] and r["fit"]["full"][3] > 0
        desired = "early60" if d < "11-02" else "same"
        signs[d] = ok and all(a[desired] < q for k, q in a.items() if k not in ("n", desired))
        if d < "11-02":
            original.append(a["same"])
            alternate.append(a["early60"])
    return {
        "checks": signs,
        "corroborates": all(signs.values()),
        "previous_mean": mean(original),
        "early60_mean": mean(alternate),
    }


def pressure(base, prior):
    rows = light(base, "contrast", prior)
    results = {}
    for d, r in rows.items():
        assert r["minutes"] == (-60 if d < "11-02" else 0)
        for p, stations in r["periods"].items():
            for v in stations.values():
                a, b = v["nominal"], v["conditional"]
                if r["minutes"] == 0:
                    assert a == b
                assert a["contrast"]["n"] == b["contrast"]["n"] == v["flow"]["n"] <= v["slots"]
                assert a["delta_h"]["n"] == b["delta_h"]["n"] <= v["flow"]["n"]
                count(v["flow"])
            if p == "all" and d < "11-02":
                results[d] = {
                    s: v["conditional"]["contrast"]["rmse"] / v["nominal"]["contrast"]["rmse"]
                    for s, v in stations.items()
                    if v["flow"]["n"] >= 0.75 * v["slots"]
                }
    return results


def review(base):
    prior = read(PREV / "cohorts.json")
    return {f.__name__: f(base, prior) for f in (clock, stages, thermal, phase, rating, pressure)}


if __name__ == "__main__":
    assert __debug__ and review(HERE) == read(HERE / "summary.json")
    print("All six Turner gauge studies checked")
