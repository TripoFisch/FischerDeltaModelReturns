"""Confirm every same-air comparison and measure sensitivity to omitted data."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import REACH, avg, contrast, group_stats, sample
from records import ROOT, finish, load

BEFORE = load(ROOT / "airsplit.json")
PRIOR = load(ROOT / "physicalclock.json")
METHODS = ("water", "hold", "rolling", "physical", "matched", "pair")
PREVIOUS = ("channel", "hold", "rolling", "physical", "equal_channel", "equal_physical")
BANDS = ("all", "day_one", "days_8_14", "changes", "day_14")


def verify(raw, h, extra):
    assert raw["methods"] == list(METHODS) + list(extra)
    assert (
        raw["archive"] == BEFORE["archive"]
        and raw["issues"].keys() == BEFORE["issues"].keys()
    )
    records = {}
    tests = {}
    if extra:
        portable = load(ROOT / "pairshadow.json")
    for d, q in raw["issues"].items():
        ref = BEFORE["issues"][d]
        assert (
            q["issue"] == ref["issue"]
            and q["receipt"] == ref["receipt"]
            and q["sites"].keys() == ref["sites"].keys()
        )
        rows = {}
        for s, site in q["sites"].items():
            bands = site[h]["band"]
            earlier = ref["sites"][s][h]
            assert tuple(bands) == BANDS
            for band, row in bands.items():
                if not row:
                    assert band == "day_14"
                    continue
                assert len(row) == 1 + len(raw["methods"]) and min(row) >= 0
                if extra:
                    values = portable["issues"][d]["sites"][s][h]["band"][band]
                    assert row[: len(values)] == values
                if band == "day_14":
                    continue
                assert row[0] == earlier[band][0]
                for j, previous in enumerate(PREVIOUS, 1):
                    p = earlier[band][1 + BEFORE["methods"].index(previous)]
                    assert abs(row[j] - p) < 1e-8
            if s in REACH["issues"][d]["new"]:
                tests.setdefault(s, []).append(
                    dict(zip(raw["methods"], bands["all"][1:], strict=True))
                )
            else:
                rows[s.removeprefix("cdec:")] = bands
        records[d] = {"scores": rows}
    return {"methods": raw["methods"], "issues": records}, {
        k: avg(a) for k, a in tests.items()
    }


def report(rows, group, m):
    data = rows["all"]
    target = ("physical", "rolling", "water", "matched", "hold")
    if m != "pair":
        target += ("pair",)
    wins = contrast(data, m, "hold", "matched")
    early = contrast(data, m, *target)
    changes = contrast(rows["changes"], m, *target)
    late = contrast(rows["days_8_14"], m, *target)
    paired = {k: sample([r[m] - r[k] for r in data["launch"].values()]) for k in target}
    criteria = {
        "all": early["mean"] < 0,
        "sites": wins["stations"] * 2 > len(data["site"]),
        "launches": wins["dates"] >= 5,
        "omit": max(early["date_omission"], early["site_omission"]) < 0,
        "week": late["mean"] < 0,
        "changes": changes["mean"] < 0,
        "interval": all(v["central_95"][1] < 0 for v in paired.values()),
    }
    return {
        "matched": wins,
        "previous": early,
        "changes": changes["mean"],
        "week": late["mean"],
        "paired": paired,
        "checks": criteria,
        "passes": all(criteria.values()),
    }


def omissions(raw, group, h):
    keys = next(iter(raw["issues"]["08-19"]["sites"].values()))[h]["omissions"].keys()
    result = {}
    for omit in keys:
        q = {}
        for d, issue in raw["issues"].items():
            rows = {}
            for s, site in issue["sites"].items():
                if s in REACH["issues"][d]["new"]:
                    continue
                prior = PRIOR["issues"][d]["sites"][s][h][omit]
                value = site[h]["omissions"][omit]
                rows[s.removeprefix("cdec:")] = {
                    "all": [site[h]["band"]["all"][0], prior, value]
                }
            q[d] = {"scores": rows}
        result[omit] = contrast(
            group_stats({"methods": ["old", "pair"], "issues": q}, group, "all"),
            "pair",
            "old",
        )
    return result


def assess(folder, s, extras=()):
    raw = load(folder / (s + ".json"))
    result = {}
    for h in ("0", "4"):
        calibrated, new = verify(raw, h, extras)
        out = result[h] = {"new": new}
        for g in ("earlier", "additional", "fixed"):
            stats = {b: group_stats(calibrated, g, b) for b in BANDS}
            rows = {b: {"n": v["n"], "scores": v["mean"]} for b, v in stats.items()}
            outcomes = {m: report(stats, g, m) for m in (extras or ("pair",))}
            if not extras:
                drops = omissions(raw, g, h)
                test = outcomes["pair"]
                test["donor_omission"] = drops
                test["checks"]["donors"] = max(v["mean"] for v in drops.values()) < 0
                test["passes"] = all(test["checks"].values())
            out[g] = {
                "bands": rows,
                "site": stats["all"]["site"],
                "launch": stats["all"]["launch"],
                "tests": outcomes,
            }
    return result


def inspect(folder):
    return assess(folder, "pairshadow")


if __name__ == "__main__":
    finish("pairshadow", inspect)
