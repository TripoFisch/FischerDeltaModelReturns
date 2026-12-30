import pytest
from packet_stream import CAPACITY, STEP, PacketStream


def test_earlier_signal_not_current():
    batch = [(i * STEP, 200.0 if i == 30 else 10.0) for i in range(40)]
    result = PacketStream().accept(40 * STEP, reversed(batch))
    assert result == PacketStream().accept(40 * STEP, batch)
    assert result.current.status == "unflagged"
    assert result.historical[30].status == "review"
    assert all(v.available_at == 40 * STEP for v in result.historical)


def test_older_revision_with_prior_context():
    p = PacketStream()
    initial = p.accept(101 * STEP, [(i * STEP, 20.0) for i in range(100)])
    event = p.accept(102 * STEP, [(75 * STEP, 600.0)])
    assert event.current is None and event.historical[0].status == "review"
    assert initial.current.reading == 20.0


def test_bound_and_unavailable():
    p = PacketStream()
    p.accept(1201 * STEP, [(i * STEP, 1.0) for i in range(1200)])
    assert p.size == CAPACITY
    z = p.accept(1202 * STEP, [(0, 20.0), (600 * STEP, 10.0)])
    assert z.outside_retention == (0, 600 * STEP) and not z.historical
    assert p.size == CAPACITY


def test_atomic_single_batch():
    p = PacketStream()
    with pytest.raises(ValueError):
        p.accept(STEP, [(0, 1.0), (0, 8.0)])
    assert p.size == 0
    assert p.accept(STEP, [(0, -9.0)]).current.reading == -9.0
