"""Audit delayed receipt eligibility and one-sided history under revisions."""

import pytest
from packet_stream import SLOTS, STEP, PacketStream


def test_newer_observations_cannot_change_older_warning():
    answers = []
    for future in [-1000.0, 230.0, 11.0]:
        review = PacketStream()
        raw = [(i * STEP, 11.0 if i < 90 else future) for i in range(100) if i != 80]
        first = review.accept(100 * STEP, raw)
        assert first.current.reading == future
        item = review.accept(101 * STEP, [(80 * STEP, 110.0)])
        assert item.current is None and len(item.historical) == 1
        answers.append(item.historical[0])
    assert answers[0] == answers[1] == answers[2]
    assert answers[0].status == "review"


def test_retention_boundary_is_conservative():
    review = PacketStream()
    end = 3 * SLOTS
    review.accept(end * STEP, [(i * STEP, 12.0) for i in range(1, end + 1)])
    revised = end - SLOTS
    decision = review.accept(
        (end + 1) * STEP, [((revised - 1) * STEP, 13.0), (revised * STEP, 200.0)]
    )
    assert decision.current is None
    assert decision.outside_retention == ((revised - 1) * STEP,)
    assert decision.historical[0].status == "review"


@pytest.mark.parametrize(
    "invalid",
    [[(2 * STEP, 4.0), (3 * STEP, 5.0)], [(STEP + 1, 22.0)], [(0, float("inf"))], []],
)
def test_invalid_receipt_leaves_both_buffers_unchanged(invalid):
    review = PacketStream()
    review.accept(STEP, [(STEP, 40.0)])
    with pytest.raises(ValueError):
        review.accept(2 * STEP, invalid)
    assert review.size == 1
    next_packet = review.accept(2 * STEP, [(2 * STEP, 42.0)])
    assert next_packet.current.reading == 42.0
    assert review.size == 2
