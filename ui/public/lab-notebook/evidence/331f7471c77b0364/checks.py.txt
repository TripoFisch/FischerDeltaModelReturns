"""Review the public results without accessing the private water histories."""

import json
from pathlib import Path
from statistics import mean

H = (1, 3, 6.5, 10, 13)


def main():
    data = [
        json.loads(Path(__file__).with_name(d + ".json").read_bytes())
        for d in ("10-18", "11-02", "11-19")
    ]
    print(
        "Files sampled at 15 minutes | raw bytes, compressed bytes | suppressed transfers | worst speed error m/s"
    )
    for r in data:
        d = r["diagnostics"]["sample"]
        for k in ("old", "area", "node", "both"):
            a = d[k]
            fields = a["precision"]
            print(
                r["old"]["day"],
                k,
                *a["sizes"][0],
                sum(b["suppressed"] for b in fields.values()),
                round(max(b.get("max_speed_error", 0.0) for b in fields.values()), 6),
            )
            if k == "both":
                assert not any(b["changed"] for b in fields.values())
    for arm in ("old", "area", "node", "both"):
        times = []
        for d in data:
            for a in d["diagnostics"].values():
                m = a[arm]
                times.extend(x for z in m["motion"] for x in z["equal"])
                if arm == "both":
                    assert all(not v["changed"] for v in m["partition"].values())
        print(arm, sum(times), "of", len(times), "identical checkpoints")
    for arm in ("old", "both", "more", "joint"):
        if arm == "more":
            data = [
                json.loads(
                    Path(__file__).with_name("seeds-" + d + ".json").read_bytes()
                )
                for d in ("10-18", "11-02", "11-19")
            ]
        table = []
        for d in data:
            obj = d[arm]
            assert (
                obj["water"] == 3318
                and len(obj["seeds"])
                == {"old": 6, "both": 6, "more": 12, "joint": 18}[arm]
            )
            for r in obj["rolls"].values():
                assert r["days"] == [2, 1]
                assert (r["hashes"][0][::6] == r["hashes"][1]) == r["same_endpoints"]
                assert r["same_endpoints"] == (arm == "both") and r["same_counts"] == (
                    arm == "both"
                )
            for row in obj["rows"]:
                assert row["hours"] in H
                for x in row["methods"].values():
                    assert max(x["exits"]) <= 3318 and min(x["exits"]) >= 0
                    assert x["mass"] <= x["places"]["matched"] + 1e-14
                    assert x["places"]["matched"] <= x["bins"]["matched"] + 1.0e-14
                    for y in (x["places"], x["bins"]):
                        assert y["pooled"][0] == y["matched"]
                        assert y["pooled"][-1] <= y["matched"] + 1.0e-14
                table.append(row)
        print(
            arm,
            "/ hours / method / mean matched place and bin %, independent and 6-seed bin %, mass gap %, mean squared bin response x 1e6, movement passes, robust advantages in both resolutions, out of 6",
        )
        for h in H:
            obs = [x["methods"] for x in table if x["hours"] == h]
            assert len(obs) == 6
            for m in obs[0]:

                def summary(r, m=m):
                    return (
                        all(
                            r[m][k]["matched"]
                            < min(r[j][k]["matched"] for j in ("sample", "five"))
                            for k in ("places", "bins")
                        )
                        and r[m]["mass"]
                        <= min(r[j]["mass"] for j in ("sample", "five")) + 0.001
                    )

                vals = [x[m] for x in obs]

                def avg(key, vals=vals):
                    return mean(key(a) for a in vals)

                print(
                    h,
                    m,
                    *(
                        f"{v * 100:.5f}"
                        for v in (
                            avg(lambda a: a["places"]["matched"]),
                            avg(lambda a: a["bins"]["matched"]),
                            avg(lambda a: a["bins"]["independent"]),
                            avg(lambda a: a["bins"]["pooled"][-1]),
                            avg(lambda a: a["mass"]),
                        )
                    ),
                    f"{avg(lambda a: a['bins']['cross']) * 1e6:.5f}",
                    sum(map(summary, obs)),
                    sum(
                        all(
                            a[k]["leave_min"] > 0 and a[k]["advantage"] > 0
                            for k in ("places", "bins")
                        )
                        for a in vals
                    ),
                )
        for d in data:
            for x in d[arm]["rows"]:
                if x["hours"] != 13:
                    continue
                m = x["methods"]
                print(
                    d[arm]["day"],
                    x["sign"],
                    "limited",
                    *(
                        round(m["limited"][k]["leave_min"] * 1e6, 5)
                        for k in ("places", "bins")
                    ),
                    *(
                        round(m[k]["bins"]["matched"] * 100, 4)
                        for k in ("sample", "limited", "curve")
                    ),
                )


if __name__ == "__main__":
    main()
