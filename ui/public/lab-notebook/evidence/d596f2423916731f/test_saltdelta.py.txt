"""Synthetic checks for strict pairing and decomposition, independent of the ledger."""
from math import isclose
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import saltdelta as sd


def row(hour, observed=1, predicted=2, **more):
    r = dict(start='first', issue=0, published=1, station='a', lead=hour,
             reading=hour * 3600, observed=observed, promoted=predicted, dsm2=3, last=4)
    return dict(r, **more)


@pytest.mark.parametrize('override', [dict(station='b'), dict(issue=2), dict(start='late'),
                                     dict(published=2), dict(reading=12*3600+1)])
def test_cannot_mix_clocks_or_sites(override):
    assert sd.change([row(6), row(12, **override)], 6)['n'] == 0


def test_duplicate_rejected():
    with pytest.raises(AssertionError):
        sd.change([row(6), row(6)], 6)


def test_trajectory_and_ties():
    rows = [row(6), row(12, 3, 4), row(18, 3, 2), row(24, 2, 2, last='')]
    c = sd.change(rows, 6)
    assert c['n'] == 3 and c['issues'] == 1 and not c['eligible']
    assert c['observed_zero'] == 1 and c['promoted']['flat_miss'] == 1
    assert c['promoted']['agreement'] == .5 and c['flat']['agreement'] == 0
    assert c['promoted']['larger'] == 1
    assert sd.level(rows)['last'] is None and sd.beat(c, 'flat') is None
    assert sd.change([row(6), row(31, 1, 3)], 25)['promoted']['sd_ratio'] is None


def test_weighting_and_offset():
    rows = [row(6, 2, 4), row(12, 2, 6), row(6, 3, 2, issue=21600, reading=43200)]
    r = sd.level(rows)['promoted']
    assert r['ordinary']['sse'] == 21
    assert r['ordinary']['centered_sse'] == 2
    assert r['ordinary']['offset_sse'] == 19
    assert r['distinct']['weight'] == 2 and r['distinct']['sse'] == 12.5
    assert isclose(r['distinct']['centered_sse'], 4/3)


def test_only_within_window():
    rows = [row(18), row(24)]
    assert sd.score({'a': rows}, ['a'], 'lead', 6, 24)['a']['6']['n'] == 0
    assert sd.score({'a': rows}, ['a'], 'lead', 6, 120)['a']['6']['n'] == 1


def test_require_two_starts_and_enough_pairs():
    rows = [row(h) for h in range(6, 37)]
    assert not sd.change(rows, 6)['eligible']
    assert sd.change(rows[:18] + [dict(r, issue=1) for r in rows[:18]], 6)['eligible']
    assert not sd.change(rows[:17] + [dict(r, issue=1) for r in rows[:18]], 6)['eligible']

