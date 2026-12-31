from waves import choose, interpolate_change, weights, HOUR


def test_consensus():
    assert weights(4., 4., (2., 5.)) == (1., 1., 1.)
    assert weights(-2., -1., (-3., -1.)) == (.5, .8, 1.)
    assert weights(2., -2., None) == (0., .2, 1.)
    assert weights(0., 1., (0., 0.)) == (0., 0., 0.)


def test_availability():
    row = dict(issue=12*HOUR, issued=10*HOUR, written=11*HOUR, point="A", sha="new")
    series = ([i*HOUR for i in range(11, 31)], list(range(20)))
    issues = [(8*HOUR, 9*HOUR, {"A": series}, "old"),
              (9*HOUR, 13*HOUR, {"A": series}, "arrived_too_late"),
              (10*HOUR, 11*HOUR, {"A": series}, "new")]
    current, prior = choose(row, issues)
    assert prior[-1] == "old"
    assert choose(row, issues[1:])[1] is None
    assert interpolate_change(row, current, prior, 18*HOUR) == (6., 6., (0., 12.))
    assert interpolate_change(row, current, prior, 17*HOUR) == (5., 5., None)
    assert interpolate_change(row, current, prior, 31*HOUR) is None
