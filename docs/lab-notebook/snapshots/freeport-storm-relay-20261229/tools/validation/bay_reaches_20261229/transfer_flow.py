"""Release is the replication unit. Retain eligible coverage and losses, including ties."""

from freeport import csv, Path, json, np
from collections import defaultdict


def stats():
    rows = list(csv.DictReader(open("freeport-storm-scores.csv")))
    good = {
        (r["issue"], r["method"], r["target"], r["band"]): r
        for r in rows
        if int(r["n"]) >= 0.8 * int(r["total"])
    }
    issues = sorted(set(r["issue"] for r in rows))
    out = {}
    for target in ["raw", "center"]:
        for band in ["all", "week1", "week2", "day14", "final4", "extension", "direct"]:
            result = out[target + "_" + band] = {}
            for m in sorted(set(r["method"] for r in rows)):
                if m.startswith("native"):
                    continue
                selected = [
                    i
                    for i in issues
                    if all((i, k, target, band) in good for k in ("flat", "last", m))
                ]
                if not selected:
                    continue

                def val(k, col="rmse"):
                    return np.array(
                        [float(good[i, k, target, band][col]) for i in selected]
                    )

                a = val(m)
                result[m] = dict(
                    n=len(a),
                    avg=a.mean(),
                    bias=val(m, "bias").mean(),
                    jump=float(abs(val(m, "step")).max()),
                    mean_net_Mm3=val(m, "net_Mm3").mean(),
                )
                against = result[m]["vs"] = {}
                for other in ["flat", "last", "level"]:
                    b = val(other)
                    rel = (a - b) / b * 100
                    against[other] = dict(
                        avg=b.mean(),
                        mean_change=(a - b).mean(),
                        median_change=np.median(a - b),
                        worst=rel.max(),
                        when=selected[rel.argmax()],
                        wins=int((a < b - 1e-9).sum()),
                        over5=int((rel > 5).sum()),
                        leave_one_out_change=[
                            float(x) for x in ((a - b).sum() - (a - b)) / (len(a) - 1)
                        ]
                        if len(a) > 1
                        else [],
                    )
    Path("freeport-transfer.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for key in ("center_final4", "raw_week2", "center_all"):
        a = out[key]
        print(key)
        for m in (
            "flat",
            "level",
            "last",
            "relax48",
            "relax96",
            "priorSlope",
            "pulse48median",
            "pulse48medianR",
            "lowermedian",
            "recession",
            "ease",
        ):
            if m not in a:
                continue
            z = a[m]
            v = z["vs"]["flat"]
            print(
                m,
                z["n"],
                round(z["avg"], 2),
                v["wins"],
                v["over5"],
                round(v["median_change"], 2),
            )
    return out


if __name__ == "__main__":
    stats()
