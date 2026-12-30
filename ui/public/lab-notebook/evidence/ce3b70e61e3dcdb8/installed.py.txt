"""Run the paired study's cases via the installed publisher, including UI status."""
import json
from pathlib import Path
from fdmr_runner import publish
import sea_cycle_fixture as fixture

expected = json.loads(Path(fixture.__file__).with_name("results.json").read_bytes())
observed = fixture.run(fixture.CASES, publish)
assert observed == expected["after"]
for name in expected["configured_missing_standard_key"]:
    row = observed[name]
    assert row["message"] == fixture.MISSING and not row["unsafe_problem"]
    assert sum(p["step"] in ("linked reach sea", "sea") for p in row["problems"]) == 1
print(json.dumps({"cases": len(observed),
                  "missing": expected["configured_missing_standard_key"],
                  "equal_to_tested_candidate": True}, indent=2))
