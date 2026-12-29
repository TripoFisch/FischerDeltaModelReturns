"""Freeze the footprint candidate with both matched and regional support."""

from common_screen import read, save, HERE, screen
from consensus import ARMS, PROBES
import sys


def choose():
    checks = screen("consensus", list(ARMS))
    stats = read(HERE / "consensus-paired.json")["stats"]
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
    if "final" in sys.argv:
        for name, r in valid.items():
            if not r["eligible"]:
                continue
            issues = []
            for mode, k in PROBES:
                x = read(HERE / f"probe{k}-{name}-robust-{mode}-summary.json")
                if not x[mode + str(k)]["verified"]:
                    issues.append(mode + str(k))
                if k == 437 and issues:
                    break
            r["failed"] = issues
        passed = sorted(
            (v["whole"], v["worst"], a)
            for a, v in valid.items()
            if v["eligible"] and not v["failed"]
        )
        result = passed[0][2] if passed else None
        print("Fixed", result)
        save("consensus-choice.json", dict(selected=result, candidates=valid))
    else:
        save("consensus-nominal.json", valid)


if __name__ == "__main__":
    choose()
