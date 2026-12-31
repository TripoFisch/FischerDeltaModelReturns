from sampling import DAY, classify, evaluate, mask, subset


def data():
    samples = [(0, 1, 3600 * (i + 1), 0, i + 1.0, 2.0) for i in range(24)]
    return samples + [
        (0, 14, 13 * DAY + 3600 * (i + 1), 0, i + 1.0, 2.0) for i in [0, 23]
    ]


def test_wrap_both_errors_together():
    reason, g = mask(data())
    assert reason == "matched"
    assert [r[1:] for r in subset([g], 1)[0]] == [(2.0, 2.0), (1.0, 2.0)]
    audit, series, result = evaluate(data())
    assert audit["matched"] == 1 and len(series) == 26
    assert result["classification"] == "too_few" and result["direct"] == result["late"]


def test_support_excludes_ambiguous_clocks_and_missing_values():
    rows = data()
    assert mask(rows[1:])[0] == "not_hourly"
    assert mask(rows[:-1])[0] == "sparse"
    assert mask(rows[:-1] + [rows[-2]])[0] == "clock"
    issue, day, t, pub, a, b = rows[-1]
    assert mask(rows[:-1] + [(issue, day, t + 1, pub, a, b)])[0] == "clock"


def test_strict_majority():
    assert classify([0.6, 0.51], 10) == "level"
    assert classify([0.6, 0.5], 10) == "mixed"
    assert classify([0.4, 0.01], 12) == "variation"
    assert classify([0.6, 0.7], 9) == "too_few"
