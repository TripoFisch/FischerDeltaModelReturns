"""Verify fresh and delayed forecasts against the corresponding channel waters."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import avg, contrast, group_stats, sample
from records import ROOT, finish, load

POINT = load(ROOT / "regionalpoint.json")
WATER = load(ROOT / "regionalheat.json")
BEFORE = load(ROOT / "phaseproof.json")
OMIT = load(ROOT / "physicalclock-checks.json")
OLD = load(ROOT / "tidalreach.json")
DRIVERS = ("regional", "advection", "difference")


def validate(raw, d, s, h, record, modes):
    ref = BEFORE["issues"][d]["sites"][s][h]["scores"]
    for b, v in record.items():
        assert len(v) == len(raw["methods"]) + 1 and min(v) >= 0 and v[0] == ref[b][0]
        scores = dict(zip(raw["methods"], v[1:], strict=True))
        for k in raw["methods"]:
            if k in ("hold", "channel", "rolling", "physical"):
                snapshot = ref[b][BEFORE["methods"].index(k) + 1]
            elif modes == DRIVERS:
                mode, method = k.split("_")
                if method == "channel":
                    archive, key = WATER, mode
                elif h == "0":
                    archive, key = POINT, k
                else:
                    continue
                snapshot = archive["issues"][d]["sites"][s]["scores"]["band"][b][
                    archive["methods"].index(key) + 1
                ]
            else:
                continue
            assert abs(scores[k] - snapshot) < 1e-8


def review(raw, h, modes):
    source = {"methods": raw["methods"], "issues": {}}
    extra = {}
    for d, q in raw["issues"].items():
        before = BEFORE["issues"][d]
        assert (
            q["receipt"] == before["receipt"]
            and q["issue"] == before["issue"]
            and q["sites"].keys() == before["sites"].keys()
        )
        rows = {}
        for s, item in q["sites"].items():
            row = item[h]
            validate(raw, d, s, h, row, modes)
            if s in OLD["issues"][d]["new"]:
                extra.setdefault(s, []).append(
                    dict(zip(raw["methods"], row["all"][1:], strict=True))
                )
            else:
                rows[s.removeprefix("cdec:")] = row
        source["issues"][d] = {"scores": rows}
    out = {"new": {s: avg(v) for s, v in extra.items()}}
    for group in ("earlier", "additional", "fixed"):
        bands = {
            k: group_stats(source, group, k)
            for k in ("all", "day_one", "days_8_14", "changes")
        }
        a = bands["all"]
        assert a["n"] == OMIT[h][group]["n"]
        tests = {}
        for mode in modes:
            for method in ("rolling", "physical"):
                key = mode + "_" + method
                matching = mode + "_channel"
                base = contrast(a, key, "hold", matching)
                combined = contrast(a, key, "hold", matching, "channel")
                prior = contrast(a, key, method, "rolling")
                paired = {
                    k: sample([v[key] - v[k] for v in a["launch"].values()])
                    for k in {method, matching, "hold", "rolling"}
                }
                gates = {
                    "joint": base["dates"] >= 5
                    and base["stations"] * 2 > len(a["site"]),
                    "shared": combined["dates"] >= 5 and combined["mean"] < 0,
                    "earlier": a["mean"][key] < OMIT[h][group]["previous_fresh"],
                    "omissions": max(
                        v[k]
                        for v in (prior, combined)
                        for k in ("mean", "site_omission", "date_omission")
                    )
                    < 0,
                    "week": contrast(
                        bands["days_8_14"], key, method, "rolling", "hold", matching
                    )["mean"]
                    < 0,
                    "changes": contrast(
                        bands["changes"], key, method, "rolling", "hold", matching
                    )["mean"]
                    < 0,
                    "range": all(r["central_95"][1] < 0 for r in paired.values()),
                }
                tests[key] = {
                    "matched": base,
                    "shared": combined,
                    "prior": prior,
                    "differences": paired,
                    "tests": gates,
                    "passes": all(gates.values()),
                }
        out[group] = {
            "all": a["mean"],
            "by_site": a["site"],
            "by_launch": a["launch"],
            "checks": tests,
            "bands": {k: z["mean"] for k, z in bands.items() if k != "all"},
        }
    return out


def analyze(folder, label, modes):
    raw = load(folder / (label + ".json"))
    assert (
        raw["archive"] == BEFORE["archive"]
        and raw["issues"].keys() == BEFORE["issues"].keys()
    )
    return {h: review(raw, h, modes) for h in ("0", "4")}


def inspect(folder):
    return analyze(folder, "pairedair", DRIVERS)


if __name__ == "__main__":
    finish("pairedair", inspect)
