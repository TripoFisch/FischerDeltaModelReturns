"""Verify every donor omission and retain the separate out-of-set stations."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import REACH, contrast, group_stats, sample
from records import ROOT, finish, load

PRIOR = load(ROOT / "jointclock.json")
FULL = load(ROOT / "phaseproof.json")
ORIGINAL = load(ROOT.parent / "heat216_weather_20261230" / "coolwindow.json")


def read_clock(raw, h):
    out = {}
    for d, q in raw["issues"].items():
        old = PRIOR["issues"][d]
        assert (
            q["sites"].keys() == old["sites"].keys()
            and q["receipt"] == old["receipt"]
            and q["issue"] == old["issue"]
        )
        out[d] = {}
        for s, entry in q["sites"].items():
            source = old["sites"][s]
            scores = entry[h]["all"]
            notes = source["scores"][h]
            ref = FULL["issues"][d]["sites"][s][h]["scores"]
            for lead, v in scores.items():
                assert v[:4] == ref[lead][:4] and abs(v[4] - ref[lead][-1]) < 1e-9
            current = scores["all"].copy()
            m = current[3:]
            for i, k in enumerate(PRIOR["omit"][1:], 2):
                m.extend([notes[i][0], entry[h][k]])
            out[d][s] = current[:3] + m
    return out


def by_group(raw, rows, h, g):
    names = [
        "channel",
        "hold",
        *[x + k for k in PRIOR["omit"] for x in ("rolling", "physical")],
    ]
    table = {
        "methods": names,
        "issues": {
            d: {
                "scores": {
                    s.removeprefix("cdec:"): {"all": v} for s, v in values.items()
                }
            }
            for d, values in rows.items()
        },
    }
    data = group_stats(table, g, "all")
    full = {k: contrast(data, "physical" + k, "rolling" + k) for k in PRIOR["omit"]}
    wins = {k: contrast(data, "physical" + k, "channel", "hold") for k in PRIOR["omit"]}
    block = sample(
        [r["physicalall"] - r["rollingall"] for r in data["launch"].values()]
    )
    overall = group_stats(
        {
            "methods": raw["methods"],
            "issues": {
                d: {
                    "scores": {
                        s.removeprefix("cdec:"): v[h]["all"]
                        for s, v in q["sites"].items()
                    }
                }
                for d, q in raw["issues"].items()
            },
        },
        g,
        "all",
    )
    prior = group_stats(ORIGINAL, g, "all")["mean"]["previous"]
    followup = {}
    for b in ("days_8_14", "changes"):
        x = group_stats(
            {
                "methods": raw["methods"],
                "issues": {
                    d: {
                        "scores": {
                            s.removeprefix("cdec:"): v[h]["all"]
                            for s, v in q["sites"].items()
                        }
                    }
                    for d, q in raw["issues"].items()
                },
            },
            g,
            b,
        )
        followup[b] = x["mean"]
    criteria = {
        "launches": wins["all"]["dates"] >= 5,
        "stations": wins["all"]["stations"] * 2 > len(overall["site"]),
        "omissions": all(
            max(z["date_omission"], z["site_omission"], z["mean"]) < 0
            for z in full.values()
        ),
        "relative": all(z["mean"] < 0 for z in wins.values()),
        "late_changes": all(
            a["physical"] < min(a["channel"], a["hold"]) for a in followup.values()
        ),
        "earlier": data["mean"]["physicalall"] < prior,
        "uncertainty": block["central_95"][1] < 0,
    }
    return {
        "n": data["n"],
        "sites": overall["site"],
        "mean": overall["mean"],
        "previous_fresh": prior,
        "leads": followup,
        "contrasts": full,
        "wins": wins,
        "block": block,
        "checks": criteria,
        "passes": all(criteria.values()),
    }


def extra(rows):
    sites = {s for item in REACH["issues"].values() for s in item["new"]}
    changes = {}
    for s in sorted(sites):
        dates = [r[s] for r in rows.values() if s in r]
        means = [sum(v) / len(v) for v in zip(*dates, strict=True)]
        effects = [means[j + 1] - means[j] for j in range(3, len(means), 2)]
        changes[s] = {
            "all": means[1:5],
            "omissions": dict(zip(PRIOR["omit"], effects, strict=True)),
        }
    return changes


def inspect(folder):
    raw = load(folder / "physicalclock.json")
    assert (
        raw["archive"] == PRIOR["archive"]
        and raw["issues"].keys() == PRIOR["issues"].keys()
    )
    result = {}
    for h in ("0", "4"):
        q = read_clock(raw, h)
        result[h] = {
            g: by_group(raw, q, h, g) for g in ("earlier", "additional", "fixed")
        }
        result[h]["new"] = extra(q)
    return result


if __name__ == "__main__":
    finish("physicalclock", inspect)
