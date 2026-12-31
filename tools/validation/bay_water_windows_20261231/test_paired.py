"""Confirm that close but unmatched records cannot enter the paired screen."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_water_windows_20261231 import paired as p  # noqa: E402

END = 30 * p.score.DAY


def pair(parameter, pub=86400, shift=0, minutes=0):
    key = p.score.Site("bay", "ndbc", "example", "test", parameter, "gauge")
    samples = []
    for i in range(1, 15):
        target = pub + i * p.score.DAY + shift
        samples.append(p.score.Sample(pub, i, target, target + 60 * minutes, 0.0, 15.0))
    return key, p.score.Offer(pub, pub - 900, ("a",), samples)


def test_complete_requires_same_issue_and_clocks():
    temperature = pair(p.T)
    rows = list(p.paired_offers([temperature, pair(p.S)], END))
    assert len(rows) == 14 and all(r[0] for r in rows)
    for other in [pair(p.S, pub=86401), pair(p.S, shift=-60, minutes=1), pair(p.S, minutes=1)]:
        assert not list(p.paired_offers([temperature, other], END))


def test_missing_day_is_partial():
    k, offer = pair(p.T)
    rows = list(p.paired_offers([(k, offer._replace(samples=offer.samples[1:])), pair(p.S)], END))
    assert len(rows) == 13 and not any(r[0] for r in rows)


def test_inclusive_bounds_and_joint_counts():
    sample = pair(p.T)[1].samples[0]
    limits = {p.T: [11.9, 21.9], p.S: [0, 32.1]}
    states, near = p.classify(sample._replace(observed=11.9), sample._replace(observed=32.1, error=1), limits)
    assert states == {"joint": "miss", "temperature": "hit", "salt": "miss"}
    assert near
    states, near = p.classify(sample._replace(observed=10, error=4), sample, limits)
    assert states["joint"] == "false" and not near


def test_earliest_counts_observation_only_once():
    rows = list(p.paired_offers([pair(p.T), pair(p.S), pair(p.T, 172800), pair(p.S, 172800)], END))
    result = p.report(rows, p.read_limits())
    assert result["total"]["pairs"] == 28
    assert result["earliest"]["pairs"] == 15
