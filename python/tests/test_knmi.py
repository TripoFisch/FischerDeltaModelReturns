"""KNMI's hourly wind (fdmr_adapters.knmi, #179), on a reply shaped as the
service's."""

import math

from fdmr_adapters import knmi

REPLY = """# BRON: KONINKLIJK NEDERLANDS METEOROLOGISCH INSTITUUT (KNMI)
# STN         LON(east)   LAT(north)  ALT(m)      NAME
# 330         4.122       51.992      11.90       Hoek van Holland
# STN,YYYYMMDD,HH,   DD,   FH
  330,20220801,    1,  270,   50
  330,20220801,    2,  360,  100
  330,20220801,    3,    0,    0
  330,20220801,    4,  990,   20
  330,20220801,    5,     ,
"""


def test_the_wind_blows_toward_the_opposite_of_where_it_comes_from():
    got = knmi.parse(REPLY)
    assert len(got) == 4  # the empty hour dropped
    t, east, north = got[0]
    assert t == 1659315600  # 2022-08-01 01:00 UTC, the end of hour 1
    assert math.isclose(east, 5.0, abs_tol=1e-9) and math.isclose(north, 0.0, abs_tol=1e-9)  # from the west: toward the east
    assert math.isclose(got[1][2], -10.0, abs_tol=1e-9)  # from the north: toward the south
    assert got[2][1:] == (0.0, 0.0) and got[3][1:] == (0.0, 0.0)  # calm, and variable


def test_the_request_names_station_quantities_and_hours():
    seen = {}

    def request(url, **kw):
        seen.update(url=url, **kw)
        return REPLY.encode()

    got = knmi.hourly_wind(330, 1659315600, 1659326400, request=request)
    assert seen["url"] == knmi.BASE and seen["method"] == "POST"
    assert seen["data"] == b"stns=330&vars=DD:FH&start=2022080101&end=2022080104"
    assert [r[0] for r in got] == [1659315600, 1659319200, 1659322800, 1659326400]
