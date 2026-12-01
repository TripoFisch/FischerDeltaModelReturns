"""The Corps' CWMS Data API adapter (#194): a series by its own name, in SI,
paged, with missing and rejected readings left out."""

import pytest

from fdmr_adapters.cwms import SOURCE, CwmsAdapter, kept
from fdmr_adapters.units import CFS
from fdmr_store import Store

SITE = "NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV"


def test_a_series_is_stored_in_si_by_its_own_name_page_by_page():
    pages = [
        {"units": "cfs", "values": [[1796068800000, 121400.0, 0], [1796072400000, None, 5]], "next-page": "abc"},
        {"units": "cfs", "values": [[1796076000000, 116000.0, 0], [1796079600000, 9.0, 17]]},  # 17: rejected
    ]
    urls = []

    def get(url):
        urls.append(url)
        return pages.pop(0)

    store = Store()
    n = CwmsAdapter(store, get).fetch(SITE, "discharge", 1796068800, 1796080000)
    assert n == 2
    v = store.values(SOURCE, SITE, "discharge", 0, 2**62)
    assert [x.t for x in v] == [1796068800, 1796076000]
    assert v[0].value == pytest.approx(121400.0 * CFS)
    assert "office=NWDP" in urls[0] and "name=BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV" in urls[0]
    assert "page=abc" in urls[1]


def test_quality_codes_and_names_are_checked():
    assert kept(0) and kept(3)  # unscreened; screened and okay
    assert not kept(5) and not kept(17)  # missing; rejected
    with pytest.raises(ValueError, match="office"):
        CwmsAdapter(Store(), lambda u: {}).fetch("BON.Flow-Out", "discharge", 0, 1)
    with pytest.raises(ValueError, match="unit"):
        CwmsAdapter(Store(), lambda u: {"units": "furlongs", "values": []}).fetch(SITE, "discharge", 0, 1)
