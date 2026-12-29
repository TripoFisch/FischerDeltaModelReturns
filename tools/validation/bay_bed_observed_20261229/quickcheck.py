"""Standard-library reproducibility checks on the derived public tables only."""

import hashlib
import json
import math
import statistics
from pathlib import Path

P = Path(__file__).resolve().parent


def sha(name):
    assert Path(name).name == name
    return hashlib.sha256((P / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify(key):
    manifest = key + ".sha256"
    for row in (P / manifest).read_text().splitlines():
        h, p = row.split("  ")
        assert sha(p) == h, p
    return sha(manifest)


def load(key):
    q = json.loads((P / (key + ".json")).read_bytes())
    assert q["identity"] == verify(key)
    return q


def timing(z):
    r = z["test"]["primary"]
    a = r["all"]
    assert a["valid"] >= 0.8 * a["expected"]
    assert math.isclose(a["opposed_percent"], 100 * a["opposed"] / a["valid"])
    out = {}
    for k, v in r["by"].items():
        events = [up - lo for _, lo, up in v["matched_minutes"]]
        assert len(events) == v["matched"] == v["lag_min"]["n"]
        assert abs(statistics.median(events) - v["lag_min"]["median"]) < 0.00011
        assert abs(statistics.fmean(events) - v["lag_min"]["mean"]) < 0.00011
        assert (
            sum(y > 0.0001 for y in events)
            <= v["lower_first"]
            <= sum(y > -0.0001 for y in events)
        )
        assert v["events_with_opposition"] <= v["mean_events"]
        lag = v["lag_min"]["median"]
        stable = abs(lag) > r["sample_min"] and max(
            v["lower_first"], v["upper_first"]
        ) * 3 >= 2 * len(events)
        for mode in ("primary", "halves", "minus10", "plus10", "even", "odd"):
            b = z["test"][mode]
            vv = b["by"][k]
            stable = (
                stable
                and b["all"]["valid"] >= 0.8 * b["all"]["expected"]
                and vv["matched"] >= 12
                and vv["lag_min"]["median"] * lag > 0
            )
        assert stable == z["consistent"][k]
        out[k] = [v["matched"], round(lag, 3), stable]
    return out


def check_period(q):
    assert q["fit_utc"] < q["test_utc"] < q["last_test_utc"]
    assert (
        q["valid_fit"] >= 0.8 * q["fit_count"]
        and q["valid_test"] >= 0.8 * q["test_count"]
    )
    assert q["score"]["n"] <= q["valid_test"]


def daily(rows, target, n):
    assert len(rows) == 14 and sum(c for c, _ in rows) == n
    value = math.sqrt(sum(c * v**2 for c, v in rows if c) / n)
    assert abs(value - target) < 1e-12


def check_skill(a, ref, coverage):
    return (
        coverage
        and a["rmse_m_s"] < ref["rmse_m_s"]
        and all(
            d["joint"] >= 12
            and d["trial_mae_min"] < d["base_mae_min"]
            and d["missed"] <= ref["direction"][k]["missed"]
            for k, d in a["direction"].items()
        )
    )


def summarize(rows):
    active = [q["score"] for q in rows.values() if q["supported"]]
    out = {}
    for arm in active[0]["arms"]:
        z = [q["arms"][arm] for q in active]
        base = [q["arms"]["previous"] for q in active]
        pooled = math.sqrt(
            sum(q["n"] * q["arms"][arm]["rmse_m_s"] ** 2 for q in active)
            / sum(q["n"] for q in active)
        )
        out[arm] = {
            "pooled": pooled,
            "wins": sum(a["rmse_m_s"] < b["rmse_m_s"] for a, b in zip(z, base)),
            "passes": sum(a["passes"] for a in z),
            "opposed_hits": sum(a["opposed_hits"] for a in z),
            "false": sum(a["opposed_false"] for a in z),
            "omitted_opposition": sum(a["opposed_misses"] for a in z),
        }
        for way in ("flood", "ebb"):
            target = [a["direction"][way] for a in z]
            matched = sum(v["joint"] for v in target)
            full = sum(v["measured"] for v in target)
            dropped = sum(v["missed"] for v in target)
            old = sum(v["measured"] - v["baseline_matched"] for v in target)
            a = sum(v["joint"] * v["trial_mae_min"] for v in target) / matched
            b = sum(v["joint"] * v["base_mae_min"] for v in target) / matched
            weighted = (
                sum(v["measured"] * v["penalized_mae_min"] for v in target) / full
            )
            miss = sum(
                q["individual"][layer][way]["observed"]
                - q["individual"][layer][way]["paired"]
                for q in z
                for layer in ("lower", "upper")
            )
            out[arm][way] = {
                "joint": matched,
                "measured": full,
                "base_missed": old,
                "missed": dropped,
                "base_mae": b,
                "trial_mae": a,
                "penalty": weighted,
                "unpaired_individual": miss,
            }
    return out


def audit():
    verify("request")
    verify("archive")
    sources = load("support")
    assert len(sources["sources"]) == 23
    assert sources["sources"]["observed.zip"]["size"] == 309993759
    assert all(
        v["pairs_valid"] <= v["pairs_present"] <= v["pairs_expected"]
        for v in sources["noaa"].values()
    )
    a = load("slack")
    b = load("independent")
    assert a["control"] == b["control"] and a["control"]["removed_gap_events"] == 1
    for k, v in a["results"].items():
        print(k, timing(v))
    count = 0
    for site, months in b["results"].items():
        for month, v in months.items():
            if "omitted" in v:
                continue
            count += 1
            print(site, month, timing(v))
    assert count == 6
    x = load("exchange")
    assert len(x["windows"]) == 4
    for pair in x["windows"].values():
        for case in pair:
            for ans in case["arms"].values():
                assert ans["closure"] < 1e-12
                check = ans["layer_rmse_m_s"] < case["arms"]["mean"]["layer_rmse_m_s"]
                for k, r in ans["directions"].items():
                    assert r["joint"] + r["missed"] == r["observed"]
                    ok = (
                        r["joint_mae_min"] < r["baseline_matching_mae_min"]
                        and r["joint"] >= max(12, 0.9 * r["observed"])
                        and r["missed"]
                        <= case["arms"]["mean"]["directions"][k]["missed"]
                    )
                    check = check and ok
                assert ans["passed"] == (check and case["valid"] >= 0.8 * case["n"])
    forecast = load("outlook")["sites"]
    drag = load("drag")["sites"]
    assert set(forecast) == set(drag)
    for site, q in forecast.items():
        if not q["supported"]:
            continue
        check_period(q)
        check_period(drag[site])
        f = q["score"]
        for k, v in f["arms"].items():
            rows = [(b["n"], b["rmse_m_s"].get(k)) for b in f["daily"]]
            daily(rows, v["rmse_m_s"], f["n"])
            assert v["passes"] == check_skill(v, f["arms"]["common"], True)
        h = drag[site]["score"]
        for v in h["balance"].values():
            assert v["momentum_residual_m_s"] < 1e-12 and v["positive_work"] <= 0
        for v in h["arms"].values():
            assert v["maximum_column_departure_m_s"] < 1e-12
            assert v["passes"] == check_skill(
                v, h["arms"]["mean"], h["n"] >= 0.8 * h["possible"]
            )
    n = sum(q["supported"] for q in forecast.values())
    better = sum(
        q["score"]["arms"]["independent"]["rmse_m_s"]
        < q["score"]["arms"]["common"]["rmse_m_s"]
        for q in forecast.values()
        if q["supported"]
    )
    print("Independent-layer accuracy wins over common tide", better, "of", n)
    print(
        "Conditional drag passes",
        {
            arm: sum(
                q["score"]["arms"][arm]["passes"]
                for q in drag.values()
                if q["supported"]
            )
            for arm in drag["SFB1323"]["score"]["arms"]
        },
    )
    lunar = load("lunar")
    for group in ("development", "reserved"):
        entries = lunar[group]
        for site, q in entries.items():
            if not q["supported"]:
                continue
            check_period(q)
            r = q["score"]
            assert r["target_mask_invariance"]
            ref = r["arms"]["previous"]
            if group == "development":
                assert (
                    abs(
                        ref["rmse_m_s"]
                        - forecast[site]["score"]["arms"]["independent"]["rmse_m_s"]
                    )
                    < 1e-12
                )
            for v in r["arms"].values():
                daily(v["daily"], v["rmse_m_s"], r["n"])
                for k, w in v["direction"].items():
                    assert w["matched"] + w["missed"] == w["measured"]
                    assert w["baseline_matched"] == ref["direction"][k]["matched"]
                    assert math.isclose(
                        w["penalized_mae_min"],
                        (w["all_matched_mae_min"] * w["matched"] + 90 * w["missed"])
                        / w["measured"],
                    )
                assert v["passes"] == check_skill(v, ref, True)
        print(group, sum(q["supported"] for q in entries.values()), "profiles")
        for arm, row in summarize(entries).items():
            print(arm, json.dumps(row, sort_keys=True))
    print("Public field audit passed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    audit()
