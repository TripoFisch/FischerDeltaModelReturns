"""Review a family of controls with identical station and horizon masks."""

import sys
from unittest.mock import patch
import numpy as np
import paired_review as pair
from paired_review import read as read, save, ts, HERE, old


def screen(group, arms, target=None, water=False):
    match = pair.truth(arms)
    save(group + "-paired.json", match)
    stats = match["stats"]
    with (
        patch.object(ts, "get", pair.get),
        patch.object(ts, "TARGET", pair.TARGET),
        patch.object(old, "save", save),
        patch.object(old, "HERE", HERE),
    ):
        scores, checks = pair.broad(arms)
        for a, r in checks.items():
            r["water"] = True
            if water:
                r["flow"] = old.hydraulics(a)
                r["water"] = all(q["safe"] for q in r["flow"].values())
            p = stats["whole"][a]
            delta = p["mean_rmse"][a] - stats["whole"]["prior"]["mean_rmse"]["prior"]
            r.update(qual_delta=delta, qual_wins=p["wins"])
            r["competitor"] = (
                all(
                    stats[h][a]["wins"] >= stats[h]["prior"]["wins"]
                    for h in ("whole", "five")
                )
                and delta < 0
            )
            if target is not None:
                series = r["targets"][target]
                full = np.array(list(series["whole"].values()))
                r.update(
                    win=int((full[:, 0] < 0).sum()),
                    rmse=np.median(full[:, 0]),
                    mae=np.median(full[:, 1]),
                )
                r["local"] = bool(
                    r["win"] > len(full) / 2 and max(r["rmse"], r["mae"]) < 0
                )
            b = r["bands"]["whole-all"]
            print(
                a,
                r["safe"],
                r["water"],
                p["wins"],
                round(delta, 3),
                r.get("win"),
                round(r.get("rmse", 0) * 100, 3),
                round(100 * b["mean"], 5),
                b["new"],
                round(b["worst"][2] * 100, 3),
            )
    save(group + "-effects.json", checks)
    save(group + "-scores.json", scores)
    return checks


if __name__ == "__main__":
    group = sys.argv[1]
    screen(group, sys.argv[3:], int(sys.argv[2]) or None, group.startswith("water"))
