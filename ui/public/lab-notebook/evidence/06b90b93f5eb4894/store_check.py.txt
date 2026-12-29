"""Run the registered paired storage comparison for Liberty Island."""

import numpy as np
from common_screen import screen, pair, read, HERE, save
from liberty_test import SHUT
from compare_west import broad
from stored_tide import MODES


def grade(scores, results, ref, arm):
    """Rebase both the paired errors and holding comparisons."""
    base = {
        c: {
            b: {n: {**s, "prior": s[ref]} for n, s in station.items()}
            for b, station in block.items()
        }
        for c, block in scores.items()
    }
    d = broad(base, arm)
    d["safe"] = all(
        not x["losses"]
        and x["new"] >= x["control"]
        and (
            not k.startswith(("whole-", "week2-"))
            or max(x["mean"], x["median"]) <= 1.0e-10
        )
        for k, x in d["bands"].items()
    )
    d["qual"] = all(
        results[k][arm]["wins"] >= results[k][ref]["wins"] for k in ("whole", "five")
    )

    def changes(b):
        z = [r[b][pair.LIB] for r in base.values() if r[b][pair.LIB]["eligible"]]
        return np.array(
            [[r[arm][k] / r["prior"][k] - 1 for k in ("rmse", "mae")] for r in z]
        )

    full, week, early = [changes(k) for k in ("whole", "week2", "d1-2")]
    d.update(
        wins=int((full[:, 0] < 0).sum()),
        median=np.median(full, axis=0).tolist(),
        early=int((early[:, 0] < 0).sum()),
        second=float(np.median(week[:, 0])),
    )
    d["site"] = bool(
        d["wins"] > len(full) / 2
        and max(d["median"]) < 0
        and d["second"] < 0
        and d["early"] > len(early) / 2
    )
    return d


def assess():
    screen("store", [SHUT, "easttest", *MODES], 404)
    scores = read(HERE / "store-scores.json")
    pairs = read(HERE / "store-paired.json")["stats"]
    original = read(HERE / "island-results.json")["easttest"]
    assert original["water"] and original["endpoints"]
    entries = {}
    for name in MODES:
        refs = ("prior", SHUT, "easttest")
        e = entries[name] = {r: grade(scores, pairs, r, name) for r in refs}
        e["passed"] = all(e[r][v] for r in refs for v in ("safe", "site", "qual"))
        print(
            name,
            e["passed"],
            [
                (
                    r,
                    e[r]["wins"],
                    e[r]["early"],
                    round(100 * e[r]["median"][0], 3),
                    round(100 * e[r]["second"], 3),
                    e[r]["safe"],
                )
                for r in refs
            ],
        )
    save("store-results.json", entries)


if __name__ == "__main__":
    assess()
