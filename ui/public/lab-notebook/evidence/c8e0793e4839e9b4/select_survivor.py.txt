"""Freeze the footprint candidate with both matched and regional support."""

from common_screen import read, save, HERE, screen
from survivor import ARMS


def choose():
    checks = screen("survivor", list(ARMS))
    stats = read(HERE / "survivor-paired.json")["stats"]
    valid = {}
    for name, d in checks.items():
        whole = d["bands"]["whole-all"]
        ok = d["safe"] and whole["new"] > 96
        ok &= all(
            d["bands"]["whole-" + suffix]["mean"] < 0 for suffix in ("all", "held")
        )
        for band in ("whole", "five"):
            v = stats[band]
            ok &= v[name]["wins"] >= v["prior"]["wins"]
            ok &= v[name]["mean_rmse"][name] < v["prior"]["mean_rmse"]["prior"]
        valid[name] = dict(
            eligible=bool(ok),
            whole=whole["mean"],
            worst=max(x["worst"][2] for x in d["bands"].values()),
            week2=d["bands"]["week2-all"]["mean"],
        )
        print(
            name,
            bool(ok),
            max(round(x["worst"][2] * 100, 3) for x in d["bands"].values()),
            sum(len(r["losses"]) for k, r in d["bands"].items() if k.endswith("-all")),
        )
    results = sorted(
        (r["worst"], r["whole"], k) for k, r in valid.items() if r["eligible"]
    )
    save(
        "survivor-choice.json",
        dict(selected=results[0][2] if results else None, candidates=valid),
    )
    print("Selected", results[:2])


if __name__ == "__main__":
    choose()
