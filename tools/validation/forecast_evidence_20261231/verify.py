"""Verify the exported table without reading raw observations or running the numerical model."""
import json
from pathlib import Path
from statistics import median
from math import isclose, isfinite, sqrt
from datetime import datetime
import sys

def verify(summary, thresholds):
    sites = summary["sites"]
    assert summary["stations"] == len(sites)
    assert len({(s["source"], s["id"]) for s in sites}) == len(sites)
    for k in ("pairs", "targets"):
        assert summary[k] == sum(s[k] for s in sites)
    assert summary["hits"] == [sum(s["hits"][i] for s in sites) for i in range(len(thresholds))]
    assert summary["error"] == (median(s["error"] for s in sites) if sites else None)
    for row in [summary, *sites]:
        assert 0 <= row["issued"] <= 60 and row["issued"] <= row["pairs"]
        assert row["targets"] <= row["pairs"]
        assert row["hits"] == sorted(row["hits"]) and len(row["hits"]) == 3
        assert 0 <= min(row["hits"]) <= max(row["hits"]) <= row["pairs"]
        assert row["error"] is None and row["pairs"] == 0 or isfinite(row["error"]) and row["error"] >= 0
        if "relative" in row:
            assert 0 <= row["relative"]["hits"] <= row["relative"]["pairs"] <= row["pairs"]
    if "relative" in summary:
        for k in ("hits", "pairs"):
            assert summary["relative"][k] == sum(s["relative"][k] for s in sites)

def main(path):
    report = json.loads(path.read_bytes())
    assert (datetime.fromisoformat(report["asOf"]) - datetime.fromisoformat(report["start"])).days == 30
    assert set(report["regions"]) == {"sf-bay-delta", "delta", "rhine-meuse", "columbia", "ny-harbor", "puget-sound",
                                      "bosporus", "humboldt-bay", "venice-lagoon", "mississippi-atchafalaya"}
    for code, region in report["regions"].items():
        c = region["coverage"]
        assert c["configured"] >= c["forecast"] >= c["matched"] >= c["mature"]
        assert bool(region["reason"]) != bool(region["measures"])
        seen, full = set(), set()
        for m in region["measures"]:
            days = m["days"]
            t = m["total"]
            assert [d["day"] for d in days] == list(range(1, 15))
            assert m["thresholds"] == sorted(m["thresholds"])
            for item in [t, *days]:
                verify(item, m["thresholds"])
            assert t["pairs"] == sum(d["pairs"] for d in days)
            assert t["hits"] == [sum(d["hits"][i] for d in days) for i in range(3)]
            for s in t["sites"]:
                rows = [p for d in days for p in d["sites"] if (s["id"], s["source"]) == (p["id"], p["source"])]
                assert sum(r["pairs"] for r in rows) == s["pairs"]
                assert isclose(s["error"], sqrt(sum(r["pairs"] * r["error"]**2 for r in rows)/s["pairs"]), rel_tol=1e-12)
                key = s["source"], s["id"], m["parameter"]
                seen.add(key)
                if m["complete"]:
                    full.add(key)
                    assert len(rows) == 14 and all(r["issued"] == s["issued"] for r in rows)
                if code == "delta":
                    assert s["reach"] == "delta"
            print(code, m["parameter"], m["role"], "full" if m["complete"] else "part",
                  t["stations"], t["pairs"], t["hits"], round(t["error"],4))
        assert len(seen) == c["matched"] and len(full) == c["mature"]
    print("All checks passed")

if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv)>1 else "sturgeon-observations.json"))
