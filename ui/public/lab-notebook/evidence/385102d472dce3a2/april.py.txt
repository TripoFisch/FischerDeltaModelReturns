"""Compare the fixed April wave replays without copying the input databases."""

import hashlib
import json
import sys
from pathlib import Path


def compare(before, after):
    a, b = [json.loads(p.read_bytes()) for p in (before, after)]
    for name in (
        "ledgers",
        "network_ledger",
        "code_sha256",
        "source_sha256",
        "transit_plan_sha256",
        "windows",
    ):
        assert a[name] == b[name]
    checks = []
    for site, entry in a["gauges"].items():
        new = b["gauges"][site]
        for key, old in entry["windows"].items():
            alt = new["windows"][key]
            assert old["matched_pairs"] == alt["matched_pairs"]
            for kind in ["hourly_or_quarter_hour", "daily_mean"]:
                for name, m in old[kind].items():
                    q = alt[kind][name]
                    assert m["pairs"] == q["pairs"]
                    checks.append(
                        {
                            "station": site,
                            "period": key,
                            "kind": kind,
                            "case": name,
                            "n": m["pairs"],
                            "old_rmse": m["rmse_m3s"],
                            "new_rmse": q["rmse_m3s"],
                            "old_peak_h": m.get("peak_error_hours"),
                            "new_peak_h": q.get("peak_error_hours"),
                            "old_recession_h": m.get("recession_half_error_hours"),
                            "new_recession_h": q.get("recession_half_error_hours"),
                        }
                    )
    return {
        "inputs": a["source_sha256"],
        "scripts": a["code_sha256"],
        "plan": a["transit_plan_sha256"],
        "output_sha256": [
            hashlib.sha256(p.read_bytes()).hexdigest() for p in (before, after)
        ],
        "ledgers_identical": True,
        "network_identical": True,
        "lag_hours": {
            site: [v["gauges"][site]["mainstem_wave_lag_hours"] for v in [a, b]]
            for site in a["gauges"]
        },
        "max_increase": max(
            r["new_rmse"] / r["old_rmse"] - 1 for r in checks if r["old_rmse"]
        ),
        "max_abs_difference": max(abs(r["new_rmse"] - r["old_rmse"]) for r in checks),
        "checks": checks,
    }


if __name__ == "__main__":
    print(
        json.dumps(compare(*[Path(s) for s in sys.argv[1:]]), indent=2, allow_nan=False)
    )
