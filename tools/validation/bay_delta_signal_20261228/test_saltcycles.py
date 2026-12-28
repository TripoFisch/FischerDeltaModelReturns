"""Independent whole-cycle checks, including missing observations and duplicate times."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import saltcycles as sc


def rows(issue=0):
    return [dict(issue=issue, published=issue+300, start='first', station='a',
                 lead=h, elapsed=h-1/12, reading=issue + h * 3600, observed=10+h%25,
                 promoted=10+h%25+(h-6)//25, dsm2=12, last=9) for h in range(6,120)]


def test_strict_complete_cycles():
    series = rows()
    assert [h for h, _, _ in sc.cycles(series, 'lead')] == [25, 50, 75]
    _, first, last = next(sc.cycles(series, 'elapsed'))
    assert first[0]['lead'] == 7 and last[-1]['lead'] == 56
    series[25]['reading'] += 1
    assert [h for h, _, _ in sc.cycles(series, 'lead')] == [50, 75]
    assert not list(sc.cycles(series[1:], 'lead'))


def test_offset_shift_and_repeat():
    samples = [(a,b) for h,a,b in sc.cycles(rows(), 'lead')]
    one = sc.report(samples)
    assert one['change']['promoted']['all']['share'] == 1
    assert one['change']['promoted']['all']['shape_rms'] == 0
    assert one['level']['fixed']['rms'] == one['level']['repeat']['rms'] == 0
    assert one['level']['promoted']['rms'] > 0 and not one['eligible']
    assert one['change']['flat']['all']['share'] is None
    samples[1][1][3]['last'] = ''
    assert 'last' not in sc.report(samples)['level']


def test_repeated_target_mass():
    all_rows = rows() + rows(25*3600)
    samples = [(a,b) for h,a,b in sc.cycles(all_rows, 'lead')]
    r = sc.report(samples)
    assert r['eligible'] and r['cycles'] == 6 and r['unique_cycles'] == 4
    assert r['change']['promoted']['distinct']['weight'] == 100
    assert r['change']['promoted']['all']['weight'] == 150


def test_no_clipping_or_discarding():
    _, first, second = next(sc.cycles(rows(), 'lead'))
    second[0]['promoted'] += 1000
    result = sc.report([(first, second)])
    assert result['level']['fixed']['nonpositive'] == 24
    assert result['n'] == 25 and not result['eligible']
    assert sc.report([])['n'] == 0

