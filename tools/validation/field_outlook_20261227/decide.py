"""Verify both archived controls, then apply the registered screening rules."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import json
import math

HERE = Path(__file__).resolve().parent
BAY = "sf-bay-delta"


def metrics(starts, band):
    groups = [x["bands"][band] for x in starts]
    n = sum(r["n"] for r in groups)
    return {k: math.sqrt(math.fsum(r["squares"][k] for r in groups) / n) for k in groups[0]["squares"]}


def verify(rows, starts, name, bands):
    origin = defaultdict(dict)
    for row in rows:
        if row[1] == "hold" and "/".join(row[2:5]) == name and row[5] in ("water_temperature", "discharge"):
            if row[5] != ("water_temperature" if "/cdec/" in name else "discharge"):
                continue
            for issue, n, a, b in row[-1]:
                origin[issue][row[0]] = (n, a, b)
    assert sorted(origin) == [s["issue"] for s in starts]
    for s in starts:
        assert len(s["history"]) == 64 and s["published"] >= s["issue"]
        for k, (lo, hi) in enumerate(bands):
            group = s["bands"][k]
            values = [origin[s["issue"]][d] for d in range(lo, hi + 1)]
            assert sum(v[0] for v in values) == group["n"] >= group["fallback"] >= 0
            for col, metric in ((1, "published"), (2, "held")):
                assert math.isclose(math.fsum(v[0] * v[col]**2 for v in values),
                                    group["squares"][metric], rel_tol=1e-10, abs_tol=1e-10)


def evaluate(study, controls):
    heat, flow = [], []
    for region, outcome in study["regions"].items():
        for name, starts in outcome["sites"].items():
            verify(controls[region], starts, name, study["bands"])
            split = len(starts) - math.ceil(len(starts) / 3)
            group = heat if region == BAY else flow
            for period, subset in (("early", starts[:split]), ("late", starts[split:])):
                print(name, period, len(subset), "starts")
                for k, (lo, hi) in enumerate(study["bands"]):
                    row = metrics(subset, k)
                    ratio = row["trial"] / row["published"]
                    other = row["trial"] / row["held"]
                    print(f"  {lo:2}-{hi:2}", *(f"{key} {v:.4f}" for key, v in row.items()),
                          f"change {100 * (ratio - 1):+.2f}%")
                    group.append((name, period, k, ratio, other, min(split, len(starts) - split) >= 3))
    assert len(heat) == len(flow) == 32
    for name, group in (("temperature", heat), ("flow", flow)):
        eligible = {s.split("/")[0] for s, _, _, _, _, ok in group if ok}
        supported = all(r[-1] for r in group) if name == "temperature" else len(eligible) >= 2
        safe = all(r[3] <= 1.05 for r in group)
        passed = supported and safe
        print(name, "qualifying rivers", sorted(eligible), "support", supported, "no excessive loss", safe)
        for phase in ("early", "late"):
            for band in (0, 1):
                pairs = [(a, b) for _, p, k, a, b, ok in group if ok and p == phase and band == k]
                if not pairs:
                    passed = False
                    continue
                wins = sum(b < 1 for _, b in pairs)
                joint = sum(max(a, b) <= 0.95 for a, b in pairs)
                distance = median(a for a, _ in pairs)
                print(phase, band, "median % change", round(100 * (distance - 1), 3),
                      "lower than hold", wins, "both by 5%", joint, "of", len(pairs))
                if name == "temperature":
                    passed &= distance <= 0.95 and (phase != "late" or wins > len(pairs) / 2)
                else:
                    passed &= joint > len(pairs) / 2
        print(name, "advance to prospective study", passed)
    for region, outcome in study["regions"].items():
        samples = [band for s in outcome["sites"].values() for issue in s for band in issue["bands"]]
        print(region, sum(x["n"] for x in samples), "pairs", sum(x["fallback"] for x in samples), "fallbacks")


if __name__ == "__main__":
    controls = json.loads((HERE.parent / "forecast_horizons/stations.json").read_bytes())["complete"]
    controls.update(json.loads((HERE / "shared.json").read_bytes())["complete"])
    evaluate(json.loads((HERE / "trials.json").read_bytes()), controls)
