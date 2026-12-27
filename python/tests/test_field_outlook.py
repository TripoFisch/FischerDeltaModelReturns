"""Forecast verification and the ecological water inputs are a single regression surface."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "tools/validation/field_outlook_20261227"


def test_saved_flow_and_temperature_trials():
    for name, args in (("bands", ["--check"]), ("decide", []), ("water_report", ["--check"])):
        result = subprocess.run([sys.executable, "-I", "-B", str(STUDY / (name + ".py")), *args],
                                capture_output=True, check=True, text=True, encoding="utf8")
        if name == "decide":
            assert result.stdout.count("advance to prospective study False") == 2


def test_public_series_are_separate_from_delta():
    bundle = json.loads((ROOT / "ui/src/ui/review/shared-days.json").read_bytes())
    delta = json.loads((ROOT / "ui/src/ui/review/forecast-days.json").read_bytes())
    assert bundle["cutoff"] == delta["cutoff"]
    series = bundle["regions"]["sf-bay-delta"]
    assert len(series) == 5
    assert sum(len(s["sites"]) for s in series if s["complete"]) == 33
    for s in series:
        assert len(s["days"]) == 14
        for i, day in enumerate(s["days"]):
            if day is None:
                assert s["area"] == "coast"
                continue
            assert "DSM2" not in day
            assert ("NOAA" in day) == (s["area"] == "bay" and i < 2)
            if day.get("NOAA"):
                assert day["NOAA"]["wins"] == (2 if s["parameter"] == "salinity" else 10)
