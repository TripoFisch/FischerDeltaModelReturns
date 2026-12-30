"""After-run sensitivity of the registered means, excluding no dates from the reported study."""

import json
from pathlib import Path
from statistics import mean


def sensitivity(cases, mode):
    reference = "without" if mode == "P" else "TL"
    starts = {}
    ratios = []
    for day, period in cases.items():
        rows = period["all"]
        starts[day] = {m: mean(row[m]["rmse"] for row in rows.values()) for m in (mode, reference)}
        for site, row in rows.items():
            new = row[mode]["rmse"]
            old = row[reference]["rmse"]
            ratios.append({"start": day, "site": site, "control": old, "trial": new, "ratio": new / old})
    changes = {d: z[reference] - z[mode] for d, z in starts.items()}
    biggest = max(changes, key=changes.get)
    remainder = {m: mean(z[m] for d, z in starts.items() if d != biggest) for m in (reference, mode)}
    omit = {d: mean(w for e, w in changes.items() if d != e) for d in changes}
    return {
        "site_starts": len(ratios),
        "better": sum(x["ratio"] < 1 for x in ratios),
        "above_five_percent": [x for x in sorted(ratios, key=lambda x: -x["ratio"]) if x["ratio"] > 1.05],
        "largest_gain_date": biggest,
        "largest_share_of_net_gain": changes[biggest] / sum(changes.values())
        if sum(changes.values()) > 0
        else None,
        "remaining_means": remainder,
        "drop_one_gain": omit,
    }


if __name__ == "__main__":
    cases = json.loads(Path(__file__).with_name("results.json").read_bytes())["cases"]
    print(
        json.dumps(
            {code: sensitivity(cases, code) for code in ("I", "P", "D", "N")}, indent=2, allow_nan=False
        )
    )
