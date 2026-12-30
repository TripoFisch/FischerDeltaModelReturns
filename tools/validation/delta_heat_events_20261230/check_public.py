"""Check public controls, heat exposure identities and event summaries."""

import math
import sys
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "delta_heat_change_20261230"
sys.path.insert(0, str(PREVIOUS))
from verify_public import gate, read, times


def guard(d, m, v):
    g = [x["discount"] - x[m] for x in d["regions"]["all"]["starts"].values()]
    assert v["discount_wins"] == sum(y > 0 for y in g)
    assert min(sum(g) - x for x in g) / (len(g) - 1) == v["discount_lowest_omission_gain"]
    ok = v["discount_wins"] >= 5 and v["discount_lowest_omission_gain"] > 0
    for k in ("base", "hold", "moving", "average", "coherence", "residual"):
        gate(d, m, k, v[k])
        ok = ok and v[k]["wins"] >= 5 and min(v[k]["omissions"].values()) > 0
        if k in ("base", "hold"):
            ok = ok and v[k]["passed"]
    assert v["passed"] == ok


def verify_dose(history, rec):
    meta = rec["meta"]
    dose = meta["exposure"]
    assert dose["driver_sha256"] == history["driver"]
    assert dose["cycle"] == history["cycle"] < dose["issue"] == history["issue"]
    assert len(dose["daily_sun"]) == 7
    for ledger in dose["ledger"].values():
        assert ledger["added"] > 0 and ledger["relative"] < 1e-7
        assert abs(ledger["end"] + ledger["out"] - ledger["added"]) / ledger["added"] < 1e-7
    assert set(meta["effects"]) == set(history["estimates"])
    for site, r in meta["effects"].items():
        source = history["estimates"][site]
        z = source["depth_m"]
        series = r["endpoints"]
        assert r["channel_hours"] == series["clock"][-1] / 3600
        assert r["effective_hours"] == series["unit"][-1] * z / 3600
        for i in range(7):
            s, u, b, c = (series[k][i] for k in ("sun", "unit", "day", "clock"))
            assert min(u, c) > 0.0
            expected = {
                "phase": (s - b) / u,
                "cumulative": s / u - mean(dose["daily_sun"][: i + 1]),
                "section": z * (s - b) / c,
            }
            for k, v in expected.items():
                assert math.isclose(v, r["changes"][k][i], abs_tol=1e-10)
        for k, w in r["weights"].items():
            flux = [
                x + source["residual_W_m2"] + y
                for x, y in zip(source["daily_demand_W_m2"], r["changes"][k], strict=True)
            ]
            scale = math.sqrt(mean(x * x for x in flux))
            assert math.isclose(w, 0.5 - 0.5 * mean(flux) / scale if scale else 0.5, abs_tol=1e-10)


def verify_scores(report, previous, controls):
    times(report, previous, controls)
    assert report["lead"]["all"]["n"] == 50345
    for m, v in report["checks"].items():
        guard(report, m, v)
    print(report["regions"]["all"]["mean"])


def verify_events(e, d):
    assert set(e["events"]) == set(d["issues"])
    observed = e["events"]
    for day, sites in observed.items():
        assert set(sites) == set(d["issues"][day]["metrics"]["all"])
        for site, r in sites.items():
            assert r["n"] == d["issues"][day]["metrics"]["all"][site]["base"]["n"]
            assert 0 < r["daily_pairs"] <= r["n"] and 0 < r["phase_n"] <= r["n"]
            assert set(r["methods"]) == set(e["summary"])
            for key, x in r["methods"].items():
                assert all(v >= 0 for v in (*x["fast"].values(), *x["clock"].values()))
                if key == "hold":
                    assert x["day"] is None and x["best"] is None and not x["same_sign"]
                else:
                    assert x["best"] == min(range(-6, 7), key=lambda i: (x["fast"][str(i)], abs(i), i))
                    if x["day"] is not None:
                        assert x["lag"] == x["day"] - r["observed_day"]
    for m, summary in e["summary"].items():
        rows = [v["methods"][m] for group in observed.values() for v in group.values() if v["observed_day"]]
        assert summary["same"] == sum(v["same_sign"] for v in rows) and len(rows) == summary["events"]
        lags = [abs(r["lag"]) for r in rows if r["lag"] is not None]
        assert summary["delay"] == (median(lags) if lags else None)
        assert summary["within_one_day"] == sum(x <= 1 for x in lags)
        assert summary["dates"] == {
            k: mean(v["methods"][m]["change"] for v in group.values()) for k, group in observed.items()
        }
        assert summary["rmse"] == mean(summary["dates"].values())
        assert summary["amplitude"] == mean(
            mean(abs(v["methods"][m]["signed_error"]) for v in group.values() if v["observed_day"])
            for group in observed.values()
        )
        passed = 3 * summary["same"] >= 2 * summary["events"]
        for ctrl in ("hold", "base"):
            c = e["summary"][ctrl]
            wins = sum(x < c["dates"][day] for day, x in summary["dates"].items())
            assert wins == summary["wins"][ctrl]
            passed = (
                passed and wins >= 5 and summary["rmse"] < c["rmse"] and summary["amplitude"] < c["amplitude"]
            )
        assert summary["passed"] == passed


def decisions(group):
    scores = {k: read(group / (k + ".json")) for k in ("daylight", "spread", "combined")}
    e = {k: read(group / ("events.json" if k == "daylight" else k + "-events.json")) for k in scores}
    levels = {}
    changes = {}
    results = {}
    for key, r in scores.items():
        levels.update(r["regions"]["all"]["mean"])
        changes.update({m: stats["rmse"] for m, stats in e[key]["summary"].items()})
        ev = e[key]["summary"]
        for m, guard_set in r["checks"].items():
            stats = {"level": guard_set["passed"], "events": ev[m]["passed"]}
            ok = guard_set["passed"]
            if key != "daylight":
                better = levels[m] < levels["residual"] and changes[m] < changes["residual"]
                stats["improves_both"] = better
                ok = ok and ev[m]["passed"] and better
            if key == "combined":
                residual = {}
                for excluded in r["stations"]:
                    residual[excluded] = mean(
                        mean(
                            row["residual"]["rmse"] - row[m]["rmse"]
                            for site, row in issue["metrics"]["all"].items()
                            if site != excluded
                        )
                        for issue in r["issues"].values()
                    )
                a, b = {
                    "pair": ("section", "daily"),
                    "unit": ("phase", "daily"),
                    "wide": ("section", "spread"),
                }[m]
                wins = levels[m] < min(levels[a], levels[b]) and changes[m] < min(changes[a], changes[b])
                stats.update(omission_gain=residual, beats_components=wins)
                ok = ok and min(residual.values()) > 0 and wins
            stats["passed"] = ok
            results[m] = stats
    return results


def main():
    prior = read(PREVIOUS / "projection.json")
    d = read(HERE / "daylight.json")
    controls = ("base", "hold", "moving", "average", "coherence", "residual", "partition", "discount")
    verify_scores(d, prior, controls)
    for date, rec in d["issues"].items():
        verify_dose(prior["issues"][date]["meta"], rec)
    e = read(HERE / "events.json")
    verify_events(e, d)
    for name in ("spread", "combined"):
        q = read(HERE / (name + ".json"))
        t = read(HERE / (name + "-events.json"))
        verify_scores(q, prior, controls)
        verify_events(t, q)
        for date, r in q["issues"].items():
            assert r["meta"]["sd_hours"] == {
                s: x["channel_hours"] for s, x in d["issues"][date]["meta"]["effects"].items()
            }
            for site, z in t["events"][date].items():
                for m in ("base", "fallback", "hold", "residual"):
                    assert z["methods"][m] == e["events"][date][site]["methods"][m]
    assert decisions(HERE) == read(HERE / "decisions.json")
    print("Checked event results, station omissions and joint tests.")


if __name__ == "__main__":
    main()
