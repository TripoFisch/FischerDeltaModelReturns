"""Guard hydraulic output timestamps independently of the terrain or region."""

import pytest

fdmr_py = pytest.importorskip("fdmr_py")


@pytest.mark.parametrize("every", [1, 3, 12, 30])
def test_only_channel_points_include_the_initial_state(every):
    """A partial interval must not add a record or move the first one earlier."""
    steps = 29
    pool = (([0.0, 1.0], [1e6, 1e6]), [(0, 0.0, 0.0, 0, [])], -1)
    # The imposed stage acts as a clock. The prescribed 100 m3/s fills
    # the pool from zero, with half a step on the initial flow of zero.
    z, q, e, p = fdmr_py.saint_venant_run(
        1,
        [],
        [pool],
        [],
        [],
        ([0.0], [], [[0.0, 0.0]]),
        5.0,
        steps,
        every,
        0.5,
        1e-10,
        [(0, [i / 100.0 for i in range(1, steps + 1)])],
        [],
        [(0, 0, [100.0] * steps)],
        points=True,
    )
    assert len(z) == len(q) == len(e) == steps // every
    assert len(p) == len(e) + 1
    for record, (levels, element) in enumerate(zip(z, e, strict=True), 1):
        step = record * every
        assert levels[0] == pytest.approx(step / 100.0)
        assert element[-1] == pytest.approx(500.0 * (step - 0.5), abs=1e-5)
