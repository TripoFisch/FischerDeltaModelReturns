"""Keep observed branch-onset tests separate from the descriptive high-flow cutoff."""

from pathlib import Path
import json
import numpy as np

from shelfcalc import partitions, learn
from sensitivity import HERE, EARLIER, inputs, score, majority, digest, read


def switches(winter):
    w = read(EARLIER / "widths.json")
    half = w["available_width_m"][1] * 0.5
    rows = [r for d, r in w["measured"].items() if not d.startswith(winter)]
    paired = [r for r in rows if r["paired"]]
    broad = [r for r in rows if r["lower"] >= half]
    least = lambda cases, k: min((r[k] for r in cases), default=None)
    return {
        "control": ["discharge", 100.0],
        "branches": ["discharge", least(paired, "discharge")],
        "width": ["discharge", least(broad, "discharge")],
        "stage": ["stage", least(paired, "stage")],
    }


def run():
    groups, level, mapped = partitions()
    data = inputs()
    earlier = read(HERE / "shelf.json")
    assert earlier["algorithm"] == digest(HERE / "shelfcalc.py")
    area = groups["shelf"] >= 0
    out = dict(
        source=digest(HERE / "shelf.json"),
        script=digest(Path(__file__)),
        registration=digest(HERE / "overflow.md"),
        columns=["count", "wet", "false_wet", "false_dry", "wrong"],
        years={},
        tests={},
        totals={},
        criteria={},
        passing=[],
    )
    prior = read(EARLIER / "transfer.json")
    for year in ("2017", "2019", "2023"):
        train = {k: r for k, r in data.items() if k[:4] != year}
        cut = out["years"][year] = switches(year)
        levels = {k: learn(train, groups[k]) for k in ("sides", "combined", "block")}
        assert all(p is not None for _, p in cut.values())
        for day, row in data.items():
            if not day.startswith(year):
                continue
            orig = majority(level < row["stage"])
            picks = {"original": orig, "static": mapped}
            low = {k: np.where(area, a < row["stage"], orig) for k, a in levels.items()}
            low["map"] = np.where(area, mapped, orig)
            trial = out["tests"][day] = {
                "q": row["discharge"],
                "stage": row["stage"],
                "active": {},
            }
            for key, (driver, v) in cut.items():
                flood = row[driver] > v if key == "control" else row[driver] >= v
                trial["active"][key] = flood
                for method, mask in low.items():
                    picks[key + "_" + method] = orig if flood else mask
            for op in ("qa", "spectral"):
                errors = trial[op] = {
                    k: score(*row[op], mask)[:5] for k, mask in picks.items()
                }
                checks = earlier["dates"][day][op]
                for method in levels:
                    assert score(*row[op], low[method])[4] == checks[method][6]
                assert (
                    errors["original"]
                    == prior["days"][day]["stated"][op]["connected"][:5]
                )
    arms = list(next(iter(out["tests"].values()))["qa"])
    for period in ("2017", "2019", "2023", "high", "low", "all"):
        cases = [
            r
            for k, r in out["tests"].items()
            if period == "all"
            or k.startswith(period)
            or (period == "low" and r["q"] <= 100.0)
            or (period == "high" and r["q"] > 100.0)
        ]
        out["totals"][period] = {
            op: {
                arm: np.sum([r[op][arm] for r in cases], axis=0).tolist()
                for arm in arms
            }
            for op in ("qa", "spectral")
        }
    for arm in arms[2:]:
        gate = arm.split("_")[0]
        result = out["criteria"][arm] = {}
        for op in ("qa", "spectral"):
            checks = result[op] = {}
            for year in ("2017", "2023"):
                group = out["totals"][year][op]
                checks[year] = group[arm][4] < min(
                    group[k][4] for k in ("original", "static", gate + "_map")
                )
            for year in ("high", "2019"):
                group = out["totals"][year][op]
                checks[year] = group[arm][4] <= group["original"][4]
            changes = {
                k: r[op]["original"][4] - r[op][arm][4] for k, r in out["tests"].items()
            }
            checks["remainder"] = sum(changes.values()) - max(changes.values())
            checks["best"] = max(changes.items(), key=lambda v: v[1])
            checks["worst"] = min(changes.items(), key=lambda v: v[1])
            checks["wins"] = sum(v > 0 for v in changes.values())
            checks["losses"] = sum(v < 0 for v in changes.values())
        if all(
            all(v[k] for k in ("2017", "2023", "2019", "high")) and v["remainder"] > 0
            for v in result.values()
        ):
            out["passing"].append(arm)
    return out


if __name__ == "__main__":
    assert __debug__
    result = run()
    print(result["passing"], result["years"])
    for k, v in result["totals"].items():
        print(k, {a: r[4] for a, r in v["qa"].items()})
    print(result["criteria"]["branches_combined"])
    print(result["criteria"]["control_block"])
    dest = HERE / "switch.json"
    body = json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if dest.exists():
        assert body == dest.read_text()
    else:
        with dest.open("x") as f:
            f.write(body)
