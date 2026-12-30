"""Public, standard-library verification of paired evidence and station omissions."""

import json
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
BANDS = {
    "all": (0, 336),
    "hour_1": (0, 1),
    "day_1": (0, 24),
    "days_2_7": (24, 168),
    "days_8_14": (168, 336),
    "day_14": (312, 336),
}
EXTRA = ("mae", "bias", "change", "minus", "plus")
RECORD = ("n", *BANDS, *EXTRA)
REFS = ("pair", "hold", "L", "base", "residual")


def means(rows):
    return {
        k: mean(row[k] for row in rows if row[k] is not None)
        for k in rows[0]
        if any(row[k] is not None for row in rows)
    }


def pool(rows, omit_site=None, omit_start=None):
    dates = {}
    sites = {}
    for row in rows:
        key, site = row["start"], row["site"]
        if site == omit_site or key == omit_start:
            continue
        for label, k in ((dates, key), (sites, site)):
            label.setdefault(k, []).append(row)
    models = rows[0]["scores"]

    def grouped(groups):
        answer = {}
        for key, group in groups.items():
            answer[key] = {}
            for name in models:
                scores = [
                    dict(zip(RECORD[1:], r["scores"][name][1:], strict=True))
                    for r in group
                ]
                answer[key][name] = means(scores)
        return answer

    d = grouped(dates)
    agg = {m: means([r[m] for r in d.values()]) for m in models}
    return agg, d, grouped(sites)


def judge(rows):
    agg, dates, sites = pool(rows)
    assert len(dates) == 7 and len(sites) == 6 and len(rows) == 39
    assert sum(r["scores"]["pair"][0] for r in rows) == 50345
    keep = {}
    for labels, omit in ((dates, "omit_start"), (sites, "omit_site")):
        keep[omit] = {k: pool(rows, **{omit: k})[0] for k in labels}
    checks = {}
    for m, measured in agg.items():
        if m in REFS:
            continue
        reference = agg["pair"]
        contrast = {
            k: reference[k] - measured[k]
            for k in ("all", "days_8_14", "mae", "change", "minus", "plus")
        }
        site = {k: a["pair"]["all"] - a[m]["all"] for k, a in sites.items()}
        start = {k: a["pair"]["all"] - a[m]["all"] for k, a in dates.items()}
        omissions = {
            label: {k: r["pair"]["all"] - r[m]["all"] for k, r in group.items()}
            for label, group in keep.items()
        }
        criteria = {
            "pair_and_hold": all(
                measured[b] < agg[ref][b]
                for ref in ("pair", "hold")
                for b in ("all", "days_8_14", "mae")
            ),
            "five_starts": sum(v > 0 for v in start.values()) >= 5,
            "four_sites": sum(v > 0 for v in site.values()) >= 4,
            "stable": all(min(r.values()) > 0 for r in omissions.values()),
            "site": all(r[m]["all"] <= 1.05 * r["pair"]["all"] for r in sites.values()),
            "lead": all(measured[k] <= 1.05 * reference[k] for k in BANDS),
            "change": contrast["change"] >= 0,
        }
        checks[m] = {
            "passed": all(criteria.values()),
            "criteria": criteria,
            "gain": contrast,
            "start": start,
            "site": site,
            **omissions,
        }
    return {"mean": agg, "checks": checks}


def check(study):
    data = json.loads((HERE / (study + ".json")).read_text())
    rows = data["rows"]
    prior = json.loads(
        (HERE.parent / "delta_heat_events_20261230/combined.json").read_text()
    )["issues"]
    met = json.loads(
        (HERE.parent / "delta_water_tags_20261230/paths.json").read_text()
    )["issues"]
    for row in rows:
        k, s = row["start"], row["site"]
        note = data["inputs"][k]
        assert note["cycle"] < note["issue"] == prior[k]["meta"]["issue"]
        assert note["water"] == met[k]["meta"]["water"]
        assert note["driver_sha256"] == met[k]["meta"]["driver_sha256"]
        assert note["sites"][s]["latest"] <= note["issue"]
        assert len({r[0] for r in row["scores"].values()}) == 1
        for m in REFS:
            ref = (met if m == "L" else prior)[k]["metrics"]["all"][s][m]
            actual = dict(zip(RECORD, row["scores"][m], strict=True))
            assert actual["n"] == ref["n"]
            assert all(
                abs(actual[n] - ref[r]) < 1e-8
                for n, r in (("all", "rmse"), ("mae", "mae"), ("bias", "bias"))
            )
    answer = judge(rows)
    assert answer == data["results"]
    print(study, {k: round(v["all"], 6) for k, v in answer["mean"].items()})
    for key, r in answer["checks"].items():
        print(key, r["passed"], [name for name, ok in r["criteria"].items() if not ok])


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        check(arg)
