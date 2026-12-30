"""Regrade aggregate scores without any station records or model caches."""
import json
from math import sqrt
from pathlib import Path
from statistics import median
import sys

DAYS = "08-19 09-03 09-18 10-03 10-18 11-02 11-19".split()


def pooled(series):
    rows = [row for row in series if row["n"]]
    n = sum(r["n"] for r in rows)
    if not n:
        return {"n": 0}
    return dict(n=n, rmse=sqrt(sum(r["rmse"] ** 2 * r["n"] for r in rows) / n),
                mae=sum(r["mae"] * r["n"] for r in rows) / n,
                wrong=sum(r.get("wrong", 0) for r in rows),
                delay=median([abs(r["delay"]) for r in rows if "delay" in r] or [None]))


def table(folder):
    data = [json.loads((folder / (d + ".json")).read_text()) for d in DAYS]
    names = list(data[0]["tests"])
    assert names[0] == "identity"
    scores = {}
    sites = data[0]["tests"]["identity"]["stations"]
    for mode in names:
        series = [r["tests"][mode] for r in data]
        for s in sites:
            for field in ("flow", "stage"):
                scores[mode, s, field] = pooled(row["stations"][s][field] for row in series)
    print("Station, quantity, n, RMSE by mode, last value RMSE for flows")
    print("Modes", *names)
    for s in sites:
        for field in ("flow", "stage"):
            stats = [scores[m, s, field] for m in names]
            assert len({a["n"] for a in stats}) == 1
            ref = pooled(r["hold"][s]["score"] for r in data if s in r["hold"]) if field == "flow" else {}
            if ref.get("n"):
                assert ref["n"] == stats[0]["n"]
            print(s, field, stats[0]["n"], *[round(a["rmse"], 6) if a["n"] else "-" for a in stats + [ref] if "n" in a])
    for mode in names:
        base = scores["identity", "TRN", "flow"]
        q = scores[mode, "TRN", "flow"]
        ratio = max(v["rmse"] / scores["identity", s, field]["rmse"]
                    for (n, s, field), v in scores.items() if n == mode and v["n"])
        series = [r["tests"][mode]["stations"]["TRN"]["flow"] for r in data]
        wins = sum(a["rmse"] < b["tests"]["identity"]["stations"]["TRN"]["flow"]["rmse"]
                   for a, b in zip(series, data))
        print(mode, "MAE RMSE abs lag wrong wins worst ratio", *[round(q[k], 6) for k in ("mae", "rmse", "delay", "wrong")], wins, round(ratio, 6))
        print("Early and late Turner RMSE", *[round(pooled(group)["rmse"], 6)
                                               for group in (series[:3], series[3:])])
        passes = (wins >= 5 and ratio <= 1.01 and all(q[k] < base[k] for k in ("mae", "rmse", "delay")))
        for key in ("rising", "falling_or_steady"):
            m = data[4]["tests"][mode]["passage"][key]
            print(key, m["wrong"], m["n"], round(m["gross"], 5), "strong opposition", m["opposed"], m["fast"])
            passes &= m["wrong"] <= m["n"] * 0.1 and 0.8 <= m["gross"] <= 1.2
        print("Pass", passes)
        checks = [r["checks"][mode] for r in data]
        print("Max residuals", *[format(max(a[k] for a in checks), ".4g") for k in ("continuity", "momentum", "closure", "peak_m")])


if __name__ == "__main__":
    table(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
