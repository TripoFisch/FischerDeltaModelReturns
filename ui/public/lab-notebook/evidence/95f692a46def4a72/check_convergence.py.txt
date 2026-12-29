"""Audit the separately registered convergence follow-up without a model build."""

import hashlib
import json
from pathlib import Path

for line in Path("precision.sha256").read_text().splitlines():
    key, file = line.split("  ")
    assert Path(file).name == file
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == key

all_cases = json.loads(Path("convergence.json").read_bytes())
for period in ("continuous", "pia"):
    outcomes = []
    for power in (4, 6, 8):
        tests = all_cases[f"{period}-{power}"]
        ranking = sorted(tests, key=lambda k: tests[k]["mean_rmse"])
        policy = [tests[k]["window_screen"] for k in ranking]
        outcomes.append((ranking, policy))
        assert len(tests) == 5
        for state in tests.values():
            assert state["closure_agrees"] and state["max_station_change_m"] < 0.001
            assert state["solver"]["net_storage_fraction_prism"] < 0.001
        peak = max(x["checks"]["maximum"]["absolute_m3s"] for x in tests.values())
        outer = max(x["checks"]["other"]["max_abs_m3s"] for x in tests.values())
        print(
            period, power, "all and outside 0.1 mm, m3/s", f"{peak:.6g}", f"{outer:.6g}"
        )
    assert outcomes[0] == outcomes[1] == outcomes[2]
print("All 30 solves retained fixed-step closures, ranks and station screens.")
