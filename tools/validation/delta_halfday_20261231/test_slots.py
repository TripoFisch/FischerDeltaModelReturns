from collections import defaultdict
from pathlib import Path

import pytest

from halfday import DAY, HALF, complete, loader, summarize


def add(group, issue, pub, n=14):
    for day in range(1,n+1):
        group[day, "DSM2", "delta", "source", "gauge", "salt", "field", "unit"].append(
            (issue, pub+day*DAY, 1., 2., pub))


def test_group_by_publication_not_nominal_and_no_substitutions():
    series = defaultdict(list)
    add(series, 1000, 1100, 13)
    add(series, 3000, 3100)
    add(series, 42000, HALF)
    add(series, DAY-1, DAY)
    add(series, DAY+HALF, DAY+HALF+1)
    final = complete(series, 0, 15*DAY+HALF)
    assert len(final)==14
    assert all({v[0] for v in group} == {42000, DAY-1} for group in final.values())


def test_more_starts_do_not_create_a_fifth_date():
    data = defaultdict(list)
    h = loader(Path(__file__).resolve().parents[1], 20*DAY)
    for i in range(8):
        add(data, i*HALF, i*HALF)
    rows = list(summarize(h,complete(data, 0, h.END)))
    assert len(rows) == 14
    assert all(s[10:15]==[8, 1., 2., None, None] for s in rows)
    add(data, 4*DAY, 4*DAY)
    assert all(s[13:15]==[1., 1.] for s in summarize(h,complete(data, 0, h.END)))


def test_past_observation_cannot_verify():
    with pytest.raises(ValueError):
        complete({(1,"DSM2"):[(5,6,1.,2.,6)]}, 0, 15*DAY)


def test_empty_and_partial_sets_keep_dates_distinct_from_starts():
    from halfday import annotate
    empty = dict(parameter="salinity", complete=False, sites={}, days=[])
    other = dict(parameter="discharge", complete=True, sites={"A":[], "B":[]},
                 days=[dict(minDates=1, maxDates=2)])
    payload = {"regions":{"sf-bay-delta":[empty, other]}}
    result = annotate(payload, {("discharge","A"):{HALF-10,HALF+10}, ("discharge","B"):{DAY}})
    assert result["sampling"] == "utc-publication-half-day"
    assert empty["dates"] == empty["startsUTC"] == []
    assert other["days"][0] == dict(minDates=1, maxDates=1, minStarts=1, maxStarts=2)
    assert len(other["startsUTC"]) == 3 and len(other["dates"]) == 2
