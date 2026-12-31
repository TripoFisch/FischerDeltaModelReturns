from influence import examine, score


def test_repeated_measurement_counts_once():
    samples = [score.Sample(i, 1, 3500, 3600, 10., 1.) for i in range(5)]
    samples.append(score.Sample(0, 1, 7000, 7100, 1., 1.))
    result = examine(samples, [2., 10.])
    assert result["distinct"] == 2 and result["repeat"] == 5
    assert result["timeShare"] == 500/501 and result["dayShare"] == 1.
    assert result["diagnostic"] == 1 and result["hits"] == [1, 6]
    assert len(samples) == 6


def test_single_perfect_target():
    result = examine([score.Sample(0, 1, 7200, 7200, 0., 0.)], [1.])
    assert result["timeShare"] == 0 and result["dayShare"] == 0 and result["diagnostic"] is None
