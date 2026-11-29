from fdmr_adapters import cmr, units


class Pages:
    """CMR as checked on 28 Nov 2026: 10 granules at 4 a page, each answer
    with a CMR-Search-After header, the last page short."""

    def __init__(self, n: int, size: int) -> None:
        self.n, self.size, self.asked = n, size, []

    def get_page(self, url, search_after):
        self.asked.append(search_after)
        k = 0 if search_after is None else int(search_after)
        got = [{"title": f"g{i}"} for i in range(k, min(k + self.size, self.n))]
        return {"feed": {"entry": got}}, str(k + self.size) if got else None


def test_search_follows_search_after_to_the_last_page():
    p = Pages(10, 4)
    got = cmr.search({"short_name": "X"}, 0, 86_400, p, page_size=4)
    assert [g["title"] for g in got] == [f"g{i}" for i in range(10)]
    assert p.asked == [None, "4", "8"]  # the short third page is the last: no fourth request


def test_search_of_exact_pages_stops_at_the_empty_one():
    p = Pages(8, 4)
    assert len(cmr.search({}, 0, 1, p, page_size=4)) == 8 and p.asked == [None, "4", "8"]


def test_iso_utc_reads_the_forms_the_adapters_see():
    t = 1795610096  # 25 Nov 2026 12:34:56 UTC
    assert units.iso_utc("2026-11-25T12:34:56.789Z") == t
    assert units.iso_utc("20261125T123456Z") == t
    assert units.iso_utc("2026-11-25 12:34:56") == t  # no zone: UTC
    assert units.iso_utc("2026-11-25T13:34:56+01:00") == t
    assert units.iso_utc("2026-11-25") == t - (12 * 3600 + 34 * 60 + 56)
