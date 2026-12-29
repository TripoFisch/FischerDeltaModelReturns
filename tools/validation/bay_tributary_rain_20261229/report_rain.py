"""Compact report cards for auditing the larger station/day tables."""

import sys

from archive_rain import IDS
from gauges_rain import read
from supply import HERE


def report(group, scope="full"):
    for name in ["independent", "routed"]:
        path = f"{name}-{scope}-{group}"
        if not (HERE / (path + ".json")).is_file():
            continue
        q = read(path)
        print(
            name,
            "n mae rmse w2 d14 Cow Cottonwood Battle BND hits fp failures vs hold/NOAA",
        )
        for key, v in q["points"].items():
            if key.startswith("bend-") and not key.startswith("bend-route"):
                continue

            def value(m, prop="rmse"):
                return "-" if not m["n"] else round(m[prop], 2)

            gate = q["failures"].get(key.removeprefix("bend-"), {})
            a = v["all"]
            print(
                key,
                a["n"],
                value(a, "mae"),
                value(a),
                value(v["w2"]),
                value(v["d14"]),
                *[value(v["sites"][s]) for s in IDS],
                a.get("hits"),
                a.get("false_positive"),
                *(
                    (len(gate.get(k, ())) for k in ["hold", "NOAA-mean"])
                    if gate
                    else ()
                ),
            )
    if (HERE / f"intervals-{group}.json").is_file():
        print("range %all %day14 %high width score")
        for key, v in read("intervals-" + group).items():
            print(
                key,
                *[round(v[k].get("cover", 0) * 100, 1) for k in ("all", "d14", "high")],
                *[round(v["all"][k], 2) for k in ("width", "score")],
            )


if __name__ == "__main__":
    report(*sys.argv[1:])
