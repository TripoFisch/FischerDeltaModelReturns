"""Regression checks for the Bonneville field studies. No network or raw data."""
from pathlib import Path
import subprocess
import sys

PATH = Path(__file__).resolve().parents[2] / "tools/validation/bonneville_20261227"


def test_bonneville_receipts_and_selection():
    for name, expected in (
        ("report", ("spring plus fall: False", "april_may plus fall: False")),
        ("check_thermal", ("temperature advance to prospective? False", "passage advance to prospective? False")),
        ("instruments", ("forebay advance False", "project advance False")),
        ("paired", ("fall forward 1 False", "Eligible for prospective work False")),
    ):
        p = subprocess.run([sys.executable, "-I", "-B", str(PATH / (name + ".py"))],
                           check=True, capture_output=True, encoding="utf8")
        assert all(line in p.stdout for line in expected)


def test_history_is_bounded_and_gaps_cannot_score_as_zero(monkeypatch):
    monkeypatch.syspath_prepend(str(PATH))
    import passage
    import thermal
    import paired

    days = passage.dates(2025, "spring")
    rows = {d: [("Sp", "1")] for d in days}
    rows[days[0]] = [("Sp", "0")]
    assert passage.counts(rows, 2025, "spring")[0][0] == 0
    for value in ([], [("Sp", "")], [("Sp", "-1")], [("Fa", "1")], [("Sp", "1")] * 2):
        rows[days[0]] = value
        assert passage.counts(rows, 2025, "spring")[0] is None

    # The first prediction uses calendar days indexed 0–6 only. An observation
    # at 7 is too recent, and day 9 is the first target.
    actual = [100] * 61
    curves = passage.curves_from_mean([1] * 61, actual.copy())
    first = passage.errors(curves, actual)[0]
    actual[7] += 400
    assert passage.errors(curves, actual)[0] == first
    actual[6] += 400
    assert passage.errors(curves, actual)[0]["recent"] != first["recent"]
    assert thermal.weight_curve(curves, [], [12] * 7) == (curves, False)
    years = {y: [10.] * 61 for y in range(2005, 2016)}
    years[2015][7] = None
    scores = paired.score_year(2015, years, [7., 16.5, 19.5])
    assert scores["recent_gap"] == 3 and scores["missing_targets"] == 0
    years[2015][60] = None
    subset = paired.score_year(2015, years, [7., 16.5, 19.5])
    assert scores["starts"] == subset["starts"]
    assert subset["measured"][:-1] == scores["measured"][:-1]
    assert subset["measured"][-1] == scores["measured"][-1] - 1
