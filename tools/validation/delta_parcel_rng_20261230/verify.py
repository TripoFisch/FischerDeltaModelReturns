"""Check the public synthetic receipt and, optionally, captured release test output."""

import argparse
import json
import re
from pathlib import Path


def read_log(path):
    text = path.read_text()
    controls = {}
    for case, count, draws, water in re.findall(
        r"control (\w+) (\d+) \[([a-f0-9, ]+)\] NetBalance \{ released: [\d.]+, in_water: ([\d.]+)",
        text,
    ):
        controls[case] = dict(count=int(count), next_draws=draws, in_water_kg=float(water))
    comparisons = {}
    for case, n, view, base, plain, draws, ledger, water in re.findall(
        r"compare (\w+) (\d+) (\w+) (\d+) (\d+) (true|false) (true|false) ([\d.]+)", text
    ):
        comparisons[f"{case}-{n}-{view}"] = {
            "changed_vs_no_markers": int(base),
            "changed_vs_32_plain": int(plain),
            "draws_match": draws == "true",
            "balance_matches": ledger == "true",
            "in_water_kg": float(water),
        }
    return dict(controls=controls, comparisons=comparisons)


def check(receipt):
    cases = {"split", "spread", "pool"}
    views = {"32-Plain", "1024-Plain", "32-Drift", "32-Tidal", "32-Handoff"}
    expected = {f"{case}-{view}" for case in cases for view in views}
    before, after = receipt["before"], receipt["after"]
    assert before["controls"].keys() == cases
    assert before["controls"] == after["controls"]
    assert before["comparisons"].keys() == after["comparisons"].keys() == expected
    for case in cases:
        control = before["controls"][case]
        assert 0 < control["count"] < 1024
        assert control["in_water_kg"] == (control["count"] / 1024 if case == "pool" else 1.5)
        for view in views:
            key = f"{case}-{view}"
            earlier, later = before["comparisons"][key], after["comparisons"][key]
            assert earlier["changed_vs_no_markers"] > 0 and not earlier["draws_match"]
            assert earlier["balance_matches"] == (case != "pool")
            assert later["draws_match"] and later["balance_matches"]
            assert later["changed_vs_no_markers"] == later["changed_vs_32_plain"] == 0
            assert later["in_water_kg"] == control["in_water_kg"]
    assert before["comparisons"]["pool-32-Drift"]["changed_vs_32_plain"] > 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--before", type=Path)
    ap.add_argument("--after", type=Path)
    args = ap.parse_args()
    record = json.loads(Path(__file__).with_name("result.json").read_text())
    check(record)
    for name, log in vars(args).items():
        if log:
            assert read_log(log) == record[name], name
    print("Checked 3 controls and 15 comparisons before and after.")
