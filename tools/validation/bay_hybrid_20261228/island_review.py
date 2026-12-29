"""Compare each active route with both the verified shut layout and the old reference."""

import numpy as np
from unittest.mock import patch
from common_screen import screen, pair, read, HERE, save, ts
from liberty_test import SHUT
from compare_west import broad

ARMS = ["easttest", "northtest", "bothtest"]


def assess():
    arms = [*ARMS, *(a + "slow" for a in ARMS)]
    cc = {}
    for c in pair.CASES:
        tag = c + "-splitcheck"
        d = read(HERE / (tag + "-error.json"))
        cc[c] = dict(
            passed=max(v["relative"] for v in d["paired"].values()) <= 1e-5
            and d["first_settings"] is None,
            comparison=d,
        )
    save("splitcheck-results.json", cc)
    all_arms = [SHUT, *arms]
    screen("routes", all_arms, 404)
    scores = read(HERE / "routes-scores.json")
    pairings = read(HERE / "routes-paired.json")["stats"]
    summary = {}
    for a in arms:
        parent = a.removesuffix("slow")
        if parent == a:
            with (
                patch.object(ts, "get", pair.get),
                patch.object(pair.old, "save", save),
                patch.object(pair.old, "HERE", HERE),
            ):
                record = pair.old.hydraulics(parent)
            good = all(v["safe"] for v in record.values())
            faults = [read(HERE / (c + "-" + a + "-law.json")) for c in pair.CASES]
            clean = all(not r["bad"] and not r["negative"] for r in faults)
        else:
            record = summary[parent]["flow"]
            good = summary[parent]["water"]
            clean = summary[parent]["endpoints"]
        row = summary[a] = dict(flow=record, water=good, endpoints=clean)
        for ref in (SHUT, "prior"):
            base = {
                c: {
                    b: {n: {**s, "prior": s[ref]} for n, s in bysite.items()}
                    for b, bysite in block.items()
                }
                for c, block in scores.items()
            }
            d = row[ref] = broad(base, a)
            d["safe"] = all(
                not x["losses"]
                and x["new"] >= x["control"]
                and (
                    not k.startswith(("whole-", "week2-"))
                    or max(x["mean"], x["median"]) <= 1e-10
                )
                for k, x in d["bands"].items()
            )

            def relative(band, base=base, a=a):
                z = [
                    v[band][pair.LIB]
                    for v in base.values()
                    if v[band][pair.LIB]["eligible"]
                ]
                return np.array(
                    [[r[a][k] / r["prior"][k] - 1 for k in ("rmse", "mae")] for r in z]
                )

            full = relative("whole")
            week = relative("week2")
            d.update(
                wins=int((full[:, 0] < 0).sum()),
                median=np.median(full, axis=0).tolist(),
                second=float(np.median(week[:, 0])),
            )
            d["site"] = bool(
                d["wins"] > len(full) / 2 and max(d["median"]) < 0 and d["second"] < 0
            )
            d["qual"] = all(
                pairings[b][a]["wins"] >= pairings[b][ref]["wins"]
                for b in ("whole", "five")
            )
        row["passed"] = bool(
            good
            and clean
            and all(
                row[ref][k] for ref in (SHUT, "prior") for k in ("safe", "site", "qual")
            )
        )
        t = row[SHUT]
        print(
            a,
            row["passed"],
            good,
            clean,
            t["wins"],
            round(t["median"][0] * 100, 3),
            round(t["second"] * 100, 3),
            round(100 * t["bands"]["whole-all"]["worst"][2], 3),
        )
    save("island-results.json", summary)


if __name__ == "__main__":
    assess()
