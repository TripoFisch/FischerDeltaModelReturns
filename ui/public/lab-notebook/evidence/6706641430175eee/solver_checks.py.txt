"""Summarize null-layout controls on identical clock and rule inputs."""

import numpy as np
from common_screen import read, screen, save, HERE, pair
import sys
from collections import Counter


def summarize(groups):
    controls = {}
    for a in groups:
        other = a + "shut" if a != "tight" else "shut"
        rows = controls[a] = {}
        for c in pair.CASES:
            keys = [c + "-" + item for item in (a, other)]
            e, f = [read(HERE / (tag + "-error.json")) for tag in keys]
            p = f["paired"]
            r = rows[c] = dict(
                rel_q=p["flow"]["relative"],
                rel_volume=p["volume"]["relative"],
                rel_ec=p["y"]["relative"],
                peak=p["y"]["max"],
                station=p["y"]["station"],
                first_flow=p["flow"]["first"],
                first_split=f["first_split"],
                first_setting=f["first_settings"],
                parts=[e["split"], f["split"]],
            )
            r["identity"] = bool(max(r["rel_q"], r["rel_volume"], r["rel_ec"]) <= 1e-5)
            if a != "tight":
                events = [read(HERE / (tag + "-why.json"))["events"][0] for tag in keys]
                r["retries"] = [len(ev) for ev in events]
                r["places"] = [
                    dict(
                        Counter(
                            step.split("at: ")[-1].strip(" }")
                            for _, block in ev
                            for step in block
                        )
                    )
                    for ev in events
                ]
            if a.startswith("valve"):
                r["laws"] = [read(HERE / (tag + "-law.json")) for tag in keys]
                for k, key in enumerate(keys):
                    law = r["laws"][k]
                    with np.load(HERE / (key + "-law.npz")) as z:
                        q = z["q"]
                        assert len(q) == law["count"]
                        law["negative_volume_proxy"] = 300 * np.maximum(0.0, -q).sum()
        print(
            a,
            sum(v["identity"] for v in rows.values()),
            max(v["peak"] for v in rows.values()),
            sum(v["first_setting"] is not None for v in rows.values()),
        )
    return controls


def assess(group, arms):
    cases = summarize(arms)
    save(group + "-numerics.json", cases)
    checks = screen("water" + group, arms, None, True)
    if group == "valve":
        for a, rows in cases.items():
            good = True
            for c, v in rows.items():
                base = cases["valvecontrol"][c]
                good = (
                    good
                    and v["identity"]
                    and v["first_setting"] is None
                    and v["retries"][0] <= base["retries"][0]
                    and all(not law["bad"] and not law["negative"] for law in v["laws"])
                )
            print(
                a,
                "all gates validated",
                bool(good),
                "retries",
                sum(v["retries"][0] for v in rows.values()),
                "failures",
                sum(v["laws"][0]["bad"] for v in rows.values()),
                "backflow",
                sum(v["laws"][0]["negative"] for v in rows.values()),
            )
            checks[a]["numerical"] = bool(good)
        save("valve-review.json", checks)


if __name__ == "__main__":
    assess(sys.argv[1], sys.argv[2:])
