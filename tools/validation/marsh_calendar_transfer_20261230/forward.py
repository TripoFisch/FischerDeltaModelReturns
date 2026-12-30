"""Transfer prior-year labels forward, preserving missing observations."""

import json

import numpy as np
from season import BASE, BAY, PROJ, SITES, classifications


def vote(values, minimum, fallback):
    wet = (values == 6).sum(axis=1)
    dry = ((values == 4) | (values == 5)).sum(axis=1)
    missing = (wet + dry < minimum) | (wet == dry)
    return np.where(missing, fallback, wet > dry), missing


def forecast(z, base, model):
    fixed, fb = vote(z[:, :, 4], 1, base)
    never = np.zeros(len(base), dtype=bool)
    out = []
    for k in range(4):
        local = z[:, k, :]
        pair = z[:, (k // 2) * 2 : (k // 2) * 2 + 2, :].reshape(len(base), 18)
        out.append(
            {
                "map": (model, never),
                "annual": (fixed, fb),
                "month": vote(local[:, 4:5], 1, fixed),
                "local": vote(local, 5, fixed),
                "season": vote(pair, 9, fixed),
            }
        )
    return out


def score(a, b):
    wet = int(np.sum(a & ~b))
    dry = int(np.sum(~a & b))
    return {
        "count": len(a),
        "false_water": wet,
        "false_dry": dry,
        "mistakes": wet + dry,
        "count_gap": abs(wet - dry),
    }


def site(data):
    xy = np.column_stack(PROJ(*np.asarray(data["points"]).T))
    assert len(xy) == 1500
    grid = classifications(xy)
    paired = forecast(grid[:, :4], np.array(data["base"]), np.array(data["wet"]))
    records = {}
    for k, month in enumerate(["02", "03", "07", "09"]):
        targets = grid[:, k + 4, :]
        clear = np.isin(targets, [4, 5, 6])
        use = clear[:, 4]
        compare = clear.all(axis=1)
        wet = targets == 6
        stats = {}
        for name, (pred, fb) in paired[k].items():
            main = score(pred[use], wet[use, 4])
            main["fallback_observed"] = int(fb[use].sum())
            main["complete"] = int(compare.sum())
            main["one_pixel_errors"] = [
                int((pred[compare] != wet[compare, j]).sum()) for j in range(9)
            ]
            main["missing"] = int((~use).sum())
            stats[name] = main
        records[month] = stats
    result = {}
    for name in records["02"]:
        summaries = [t[name] for t in records.values()]
        row = {
            k: int(sum(s[k] for s in summaries))
            for k in summaries[0]
            if k != "one_pixel_errors"
        }
        row["one_pixel_errors"] = np.sum(
            [s["one_pixel_errors"] for s in summaries], axis=0
        ).tolist()
        row["wins_against_both"] = sum(
            t[name]["mistakes"] < min(t[x]["mistakes"] for x in ("map", "annual"))
            for t in records.values()
        )
        result[name] = row
    for name, r in result.items():
        r["passes"] = bool(
            all(
                r["mistakes"] < result[c]["mistakes"]
                and r["false_water"] <= 1.05 * result[c]["false_water"]
                for c in ("map", "annual")
            )
            and r["wins_against_both"] >= 3
        )
        print(
            name,
            *[
                r[k]
                for k in (
                    "count",
                    "false_water",
                    "false_dry",
                    "mistakes",
                    "count_gap",
                    "wins_against_both",
                    "passes",
                )
            ],
            r["one_pixel_errors"],
        )
    return {"totals": result, "months": records}


if __name__ == "__main__":
    data = {
        r["id"]: r for r in json.loads((BASE / "atlas" / "mask.json").read_bytes())[BAY]
    }
    report = {k: site(data[k]) for k in SITES}
    (BASE / "season" / "transfer.json").write_text(json.dumps(report, indent=1) + "\n")
