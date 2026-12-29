"""Require a single guard correction, all declared cases and all joint checks."""

from pathlib import Path

from seasonal_inputs import DATES, SITES, lock, read
from seasonal_models import STRESSES
from seasonal_totals import main


def confirm():
    lock("ledger.sha256")
    lock("report.sha256")
    old = Path("seasonal_report.py").read_bytes()
    new = Path("seasonal_totals.py").read_bytes()
    pattern = b"assert len(checks) == 80"
    assert old.count(pattern) == 1
    assert new == old.replace(pattern, b"assert len(checks) == 40")
    dates = []
    count = 0
    traces = 0
    permitted = 0
    for season in ("autumn", "spring"):
        for date, issue in read(season)["issues"].items():
            dates.append(date)
            assert set(issue["scenarios"]) == set(STRESSES)
            for row in issue["scenarios"].values():
                assert set(row["sites"]) == set(SITES)
                count += len(row["sites"])
                traces += row["checks"]["traces"]
                permitted += int(row["checks"]["paired"]["eligible"])
    assert sorted(dates) == sorted(DATES)
    assert count == 80 and len(dates) * len(STRESSES) == 40
    main()
    audit = read("report")["audit"]
    assert audit["traces"] == traces and audit["paired"] == permitted


if __name__ == "__main__":
    confirm()
